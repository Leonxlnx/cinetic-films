from mobile2 import *
sources=(work.parent/'projects/lens/credits.md').read_text(encoding="utf-8-sig")
photos=sources.split("## Photography",1)[1].split('## Sound',1)[0].strip()
assert photos.count('creativecommons.org/licenses/by/')==6
notes="""A study of on-device translation with Google Lens. The fictional story combines several locations. The shot through the phone reconstructs a translation of the Japanese ramen sign. Sign lettering, water simulations and transformed food imagery were created for the film. Google and Google Lens are trademarks of Google LLC. [Material Icons](https://developers.google.com/fonts/docs/material_icons) by Google, scaled and tinted under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Google Sans and Dela Gothic One under the SIL Open Font License.

'Neon' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au

[Recording](https://www.scottbuckley.com.au/library/neon/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Three excerpts edited, crossfaded and mixed with sound effects. Public domain rain by ジダネ and water recordings by stephan. Kenney sound collections under CC0. Excerpts retimed, filtered and placed in stereo.

"""+photos
if __name__=="__main__":
    add("lens","projects/lens/prev/tokyo-01.mp4","2679dd15cc912ec27917f65cb41650c93e7410d0338323f011ac5e8899fe4be9","Google-Lens.mp4","A Word in Tokyo","Google Lens",notes.replace('\n',' '),notes)

