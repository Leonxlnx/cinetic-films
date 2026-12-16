from mobile2 import *
stellar="""A study of the Stellarium desktop time controls and the 8 April 2024 Dallas solar eclipse. Independent study. No endorsement by Stellarium or NASA. A reconstructed Stellarium 26.3 desktop surrounds the astronomical imagery. The two stated durations are rounded. The sign, glass exposures, projected crescents and street canyon are cinematic effects.

'The Climb' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au

[Recording](https://www.scottbuckley.com.au/library/the-climb/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Two passages trimmed, crossfaded and mixed with effects.

Dallas eclipse footage courtesy of NASA/Vanessa Thomas. [2024 Total Solar Eclipse Imagery](https://svs.gsfc.nasa.gov/14572/), tracked, cropped, graded and retimed. The diamond ring uses a reversed excerpt and extended corona. Dallas skyline by Carol M. Highsmith, The Lyda Hill Texas Collection, Library of Congress, Prints and Photographs Division, [LCCN 2014632132](https://www.loc.gov/item/2014632132/), cropped, masked, relit and mapped onto mechanical signs. JPL Horizons supplied astronomical positions.

[Stellarium](https://stellarium.org/) identity and controls by the [Stellarium project](https://github.com/Stellarium/stellarium/tree/v26.3), [source license](https://github.com/Stellarium/stellarium/blob/v26.3/COPYING). DM Sans and Instrument Serif. Solid surfaces use [Cloud Layers by Greg Zaal](https://polyhaven.com/a/cloud_layers) and [Painted Plaster Wall by Amal Kumar](https://polyhaven.com/a/painted_plaster_wall), Poly Haven CC0. CC0 production sounds from Kenney and BigSoundBank, trimmed, filtered, pitched and layered."""
lr="""A study of masking and selective adjustments in Adobe Lightroom. Two photographs of the Matterhorn were made on different dates. The time values describe the photographs. The exposure control is part of the editing demonstration. The moving plates, color separation and animated lake are cinematic effects. Masking controls reconstructed with Adobe’s product artwork. Source Serif 4 and Source Sans 3 by Adobe.

'Escape Velocity' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au

[Recording](https://www.scottbuckley.com.au/library/escape-velocity/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Excerpt synchronized to picture and mixed with sound effects.

[Matterhorn](https://www.flickr.com/photos/31176607@N05/23979169808/) and [Matterhorn, Switzerland](https://www.flickr.com/photos/31176607@N05/48833867251/) by [Michael Kuhn, kuhnmi](https://www.flickr.com/photos/31176607@N05/), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Cropped, masked, recolored and animated. Daylight photograph projected over reconstructed terrain. Lake photograph separated into layers for the reflection. [Kloofendal 38d Partly Cloudy, Pure Sky](https://polyhaven.com/a/kloofendal_38d_partly_cloudy_puresky) by Greg Zaal with sky edits by Jarod Guest, Poly Haven CC0. CC0 production sounds from Kenney, themightyglider, Thimras and Peludo, edited and mixed.

Terrain derived from [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/), cropped, smoothed and fitted to the ridge.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved."""
films=[
("stellarium","projects/stellarium/review/mobile1.mp4","ece606e1e0372dc2d3808c3bbd732e56f617217a5920178195b003bb0e84a979","Stellarium-Time.mp4","The sky, on your time","Stellarium",stellar),
("lightroom","projects/lightroom/draft-a.mp4","58b983e3a961cbe4440ac836d32a7c035189a77938fcf4e275a81fce94a1c679","Lightroom-Masking.mp4","A Second of Light","Adobe Lightroom",lr)]
if __name__=="__main__":
    for key,source,sha,name,title,feature,notes in films:
        add(key,source,sha,name,title,feature,notes.replace('\n',' ').replace('> ',''),notes)

