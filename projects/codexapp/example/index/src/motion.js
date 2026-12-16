const mark = document.querySelector("#symbol");
const logo = mountSymbol(mark);

if (matchMedia("(hover: hover)").matches) {
  mark.onpointerenter = logo.open;
  mark.onpointerleave = logo.close;
  mark.onpointermove = logo.follow;
  mark.onfocus = () => {
    if (mark.matches(":focus-visible")) logo.open();
  };
  mark.onblur = logo.close;
}

if (matchMedia("(hover: none)").matches) {
  mark.setAttribute("aria-pressed", "false");
  mark.onclick = () => {
    const open = logo.toggle();
    mark.setAttribute("aria-pressed", String(open));
  };
}
