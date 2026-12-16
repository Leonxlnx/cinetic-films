"""Run one heavy local job at a time, in order of arrival. Call from the project root.

    .venv/Scripts/python.exe projects/queue_run.py figma -- .venv/Scripts/python.exe projects/figma/render.py ...

The OS releases the gate on process exit. Each ticket also records its child's identity
so that a surviving render keeps its place even if its parent shell disappears.
"""
from pathlib import Path
import contextlib, datetime as dt, json, os, re, shutil, subprocess, sys, time, uuid
import psutil
import guard
from limit import Ceiling

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'work' / 'queue'
FOLDER.mkdir(exist_ok=True, parents=True)
MEM = 10
GIB = 1024 ** 3


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def ident(pid):
    with contextlib.suppress(psutil.Error):
        return [pid, psutil.Process(pid).create_time()]
    return None


def alive(key):
    if not key:
        return False
    try:
        p = psutil.Process(key[0])
        return p.is_running() and abs(p.create_time() - key[1]) < .02
    except psutil.AccessDenied:
        return True
    except psutil.Error:
        return False


def active():
    tickets = []
    for f in sorted(FOLDER.glob('*.job')):
        try:
            t = json.loads(f.read_text(encoding="utf-8"))
            if alive(t.get('host')) or alive(t.get('child')):
                tickets.append((f, t))
        except (OSError, ValueError, TypeError):
            continue
    return tickets


def snapshot():
    return [(v['name'], 'running' if alive(v.get('child')) else 'waiting', v['start']) for _, v in active()]


@contextlib.contextmanager
def gate():
    fp = (FOLDER / 'access.lck').open('a+b')
    try:
        if fp.tell() == 0:
            fp.write(b'\x00')
            fp.flush()
        fp.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(fp.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
            return
        yield True
    finally:
        fp.close()


def save_ticket(f, data):
    tmp = f.with_suffix('.tmp')
    tmp.write_text(json.dumps(data), encoding='utf-8')
    for retry in range(10):
        try:
            os.replace(tmp, f)
            return
        except PermissionError:
            if retry == 9:
                raise
            time.sleep(.025)


def release_ticket(ticket):
    """A brief Windows sharing violation during an active() scan must not hide a child's result."""
    for attempt in range(10):
        try:
            ticket.unlink(missing_ok=True)
            return
        except OSError as exc:
            if getattr(exc, 'winerror', None) not in (5, 32, 33):
                raise
            if attempt == 9:
                # The record is already durable. The pid + creation checks in active()
                # skip this ticket as soon as the host exits.
                print(f'[queue] completed ticket still open {ticket.name}', file=sys.stderr, flush=True)
                return
            time.sleep(.025 * (attempt + 1))


def telemetry():
    ram = 0
    for p in [psutil.Process(), *psutil.Process().children(recursive=True)]:
        with contextlib.suppress(psutil.Error):
            ram += p.memory_info().rss / GIB
    gpu = guard.gpu_memory()
    return dict(cpu_all_pct=psutil.cpu_percent(interval=None), job_ram=round(ram, 3), ram_free=round(psutil.virtual_memory().available / GIB, 2),
                disk_free=round(shutil.disk_usage(ROOT).free / GIB, 2),
                commit_free=round(avail, 2) if (avail:=guard.commit_room()) is not None else None,
                gpu_dedicated=round(gpu[0], 3) if gpu else None,
                gpu_shared=round(gpu[1], 3) if gpu else None)


def run(name, args, retry=None):
    limits=None
    # The supervisor only polls and takes measurements. Keep it schedulable
    # when below-normal background work is starved. The child still inherits
    # the bounded Windows job, or runs below normal if that facility fails.
    if os.name == 'nt':
        with contextlib.suppress(psutil.Error):
            psutil.Process().nice(psutil.NORMAL_PRIORITY_CLASS)
    psutil.cpu_percent(interval=None)
    position = time.time_ns()
    if retry is not None:
        if not re.fullmatch(r'\d{20}-[0-9a-f]{8}', retry):
            raise ValueError('Supply the identifier of an unsuccessful job.')
        history = [json.loads(row) for row in (FOLDER/'records.jsonl').read_text(encoding='utf-8-sig').splitlines() if row.strip()]
        last = next((e for e in reversed(history) if e['name']==name), None)
        if not last or last['event']!='exit' or last['id']!=retry or not last['code']:
            raise ValueError('Only the last failed job for this project may resume its queue position.')
        if any(t['name']==name for _,t in active()):
            raise ValueError('A job for this project is already pending.')
        position = int(retry.split('-')[0])
    ticket = FOLDER / f'{position:020d}-{uuid.uuid4().hex[:8]}.job'
    data = dict(name=name, host=ident(os.getpid()), start=now())
    if retry is not None:
        data['retry_of']=retry
    save_ticket(ticket, data)
    def log(event, **fields):
        record = dict(utc=now(), name=name, id=ticket.stem, event=event,
                      cpu_cap_pct=limits.percent if limits else None, **fields)
        with (FOLDER / 'records.jsonl').open('a', encoding='utf-8') as fp:
            fp.write(json.dumps(record, separators=(',', ':')) + '\n')
    try:
        prior = None
        while True:
            jobs = active()
            ahead = tuple(t['name'] for path, t in jobs if path < ticket or (path!=ticket and alive(t.get('child'))))
            if ahead != prior and ahead:
                print(f'[queue] {name} waiting for {", ".join(ahead)}', file=sys.stderr, flush=True)
            prior = ahead
            if not ahead:
                with gate() as locked:
                    if locked and next(iter(active()), [None])[0] == ticket:
                        guard.budget(ROOT, MEM)
                        print(f'[queue] {name} started {now()} | {guard.report(ROOT)}', file=sys.stderr, flush=True)
                        limits=Ceiling()
                        flags=0
                        if os.name=='nt':
                            flags=psutil.NORMAL_PRIORITY_CLASS if limits.handle else psutil.BELOW_NORMAL_PRIORITY_CLASS
                            note=f'{limits.percent}% CPU ceiling' if limits.handle else 'below normal priority'
                            print(f'[queue] {name} resource policy: {note}',file=sys.stderr,flush=True)
                        proc = subprocess.Popen(args, creationflags=flags)
                        data.update(child=ident(proc.pid))
                        save_ticket(ticket, data)
                        started = time.monotonic()
                        log('start', **telemetry())
                        while proc.poll() is None:
                            try:
                                proc.wait(12)
                            except subprocess.TimeoutExpired:
                                state=telemetry()
                                log('sample', **state)
                                limits.adapt(state['cpu_all_pct'])
                        elapsed = round(time.monotonic() - started, 2)
                        log('exit', seconds=elapsed, code=proc.returncode, **telemetry())
                        print(f'[queue] {name} finished in {elapsed:.2f}s with code {proc.returncode}', file=sys.stderr, flush=True)
                        return proc.returncode
            time.sleep(4 if ahead else 1.5)
    finally:
        if not alive(data.get('child')):
            release_ticket(ticket)


if __name__ == '__main__':
    a = sys.argv[1:]
    retry = None
    if len(a)>3 and a[1]=='--retry':
        retry = a[2]
        a = a[:1]+a[3:]
    if not a or a == ['--status']:
        print(snapshot() or 'queue empty', telemetry())
    elif len(a) < 3 or not re.fullmatch(r'[\w-]+', a[0]) or a[1] != '--':
        sys.exit('Usage: queue_run.py slug [--retry failed-id] -- program arg1 ...')
    else:
        sys.exit(run(a[0], a[2:], retry=retry))
