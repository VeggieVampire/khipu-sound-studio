<!-- FIXED_COMPLEMENTARY_UPDATE -->
## Latest fixed complementary-cord experiment

[Read the full report](reports/fixed_complementary/report.html) and [all pair outcomes](reports/fixed_complementary/all_pair_outcomes.csv). The fixed S→Z down / Z→S up rule and exact spacing ratios were applied across 677 khipus. The longest nonconstant match remains four notes. One adjacent sibling pair matches (KH0360 p49/p50); two additional relationships match only under the separately labeled consecutive-row adjacency definition. All KH0360 failures and neighboring-cord records are included.

Across 5,997 joint-bundle/block randomizations, no excess match frequency was detected. The original alto match's two- and five-semitone changes remain unexplained by the tested turn/type features. P48 has S **cord** twist and no knots. The six documented Puruchuco accounting controls have zero eligible pairs, preventing a useful accounting-rate comparison. Only 64 historical note events have transcribed pitches; the full twenty-score comparison remains incomplete.

<!-- END_FIXED_COMPLEMENTARY_UPDATE -->

<!-- SOUND_PATTERN_UPDATE -->
## Newly archived primary music sources

The [Real Biblioteca item](https://rbdigital.realbiblioteca.es/s/manuscritos-de-am-rica/item/11272) exposes a [IIIF manifest](https://rbdigital.realbiblioteca.es/files/manifests/II_00343-351.json). All eighteen original music plates E176–E193 are now archived locally, with attribution to Real Biblioteca / Patrimonio Nacional, II/344. The library page asks for permission to publish its images; no images were published or uploaded. Source URLs, SHA256 hashes and the retained reproduction notice are in `data/source_manifest_codex_v2.json`. All twenty works are linked to their original plates in `data/processed/codex_sources_v2.json`, with full-transcription status explicitly false.

Also archived: Carlos Vega, *Colección de música popular peruana* (1979), [university repository record](https://repositorio.uca.edu.ar/handle/123456789/996?mode=full), which records CC BY-NC-SA 4.0; and Diana Fernández Calvo, *La música en el códice del obispo Baltasar Jaime Martínez Compañón* (2013), [university repository record](https://repositorio.uca.edu.ar/handle/123456789/992). The 1979 melodic restorations and the 2013 selected examples are not a complete literal transcription of all manuscript parts. They have not been fed into the interim sound-pattern search. The earlier source/access history follows.
<!-- END_SOUND_PATTERN_UPDATE -->

# Sources, provenance and access record

Research date: 2026-11-30, America/Chicago. Retrieval timestamps in the machine manifest are UTC and may read 2026-12-01. Do not confuse source date, edition date and download date.

## Khipu source data

1. **Open Khipu Repository**, [repository](https://github.com/khipulab/open-khipu-repository), commit `4039ca51f4de661d80d0160596309c983a62a9c7`. Snapshot includes the original SQLite database, KH registry, later archival files, README, contributors and MIT license. Read-only extraction exports every SQLite table. [Repository DOI](https://doi.org/10.5281/zenodo.18025748). Per-object dates/provenance are the source's recorded fields; unknown dates stay unknown. Do not label every object securely pre-Columbian without checking its metadata.
2. **Ashok Khosla and named source recorders, Khipu Field Guide**, [catalog index](https://www.khipufieldguide.com/sketchbook/index.html), [format specification](https://www.khipufieldguide.com/databook/KFGExcelSpecification.html), [database construction](https://www.khipufieldguide.com/databook/DatabaseBuild.html). Downloaded all 677 workbook links found in this index. The site's narrative corpus count is different; this project does not claim that 677 is every known khipu. Workbooks retain their License and Description, metadata, author/contributor attribution, notes and change logs. The KFG is a curated derivative with repairs and additions, not an independent replicate of OKR.
3. **UR087–UR093**, KFG aliases map to KH0323–KH0329. Source spreadsheets identify Carrie Brezine for the first six and Gary Urton for UR093. Priority catalog pages, original sketch HTML and thumbnails were also downloaded. Thumbnails/schematics are symbolic representations; positions must be taken from data rather than diagram pixels. The interface links to full source schematics for every object; only priority schematic assets are archived here.
4. **[khipu.org](https://www.khipu.org/)** returned a minimal redirect-to-`/lander` document in the local request. It did not provide a research dataset in this retrieval. The raw response is retained; no historical data were fabricated or substituted.

## Colonial musical sources

**Hanacpachap cussicuinin (1631)**. Compilation traditionally associated with Juan Pérez Bocanegra's Ritual formulario; composer not established here. Data source actually analyzed: Paco Marmol & Manolo Casaus, CPDL edition ©1999, [two-page PDF hosted by NCMEA](https://www.ncmea.net/wp-content/uploads/2024/04/Hanacpachap.pdf). The score explicitly permits distribution, duplication, performance and recording. Original PDF preserved; full rhythm events manually transcribed separately for four voices. The modern edition is not the original 1631 printing.

Original 1631 printed pages are located at [p.708, tiple/tenor](https://commons.wikimedia.org/wiki/File:Juan_Perez_Bocanegra_1631_Ritual_Formulario_p-708_Hanac_pachap_cussicuinin_TIPLE_TENOR.png) and [p.709, alto/baxo](https://commons.wikimedia.org/wiki/File:Juan_Perez_Bocanegra_1631_Ritual_Formulario_p-709_Hanac_pachap_cussicuinin_ALTO_BAXO.png). The description identifies the historical printing and public-domain status. Local image requests returned HTTP 403; these facsimiles are **located, not archived or used for the event transcription**.

An [Amaranth Publishing MIDI link](https://www.amaranthpublishing.com/hanac.htm) was located, but local MIDI retrieval produced HTTP 403 HTML. `data/raw/music/hanac.mid` is retained retrieval evidence only, is explicitly marked invalid in the manifest, and is not parsed as MIDI.

**Martínez Compañón / Trujillo del Perú, 1782–1785**, [primary collection catalog, Real Biblioteca II/344 via Cervantes Virtual](https://www.cervantesvirtual.com/obra/trujillo-del-peru--volumen-ii/), [folio index](https://www.cervantesvirtual.com/obra-visor/trujillo-del-peru--volumen-ii/html/). The music occupies E176–E193. There are twenty works across eighteen plates; E179 and E191 each contain two works. Local archive page/image requests returned HTTP 403, although the web research tool could read the catalog. The registry links all twenty; do not count registry entries as downloads.

**Tiziana Palmiero (2011)**, [Tupamaro de Caxamarca](https://www.scielo.cl/scielo.php?pid=S0716-27902011000200002&script=sci_arttext), Revista Musical Chilena 65(216). Scholarly score examples reproduce/edit E188 and E191(b). Their [example 1](https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-01.jpg) and [example 2](https://www.scielo.cl/fbpe/img/rmusic/v65n216/fig02-02.jpg) were downloaded unchanged and opening measures 1–7 transcribed for violin and bass; vocals rest in those excerpts. Preserve attribution; no blanket relicensing of the modern score images is asserted. The article discusses possible theatrical relationships to the Inca's death; that is not proof that these tunes are pre-Columbian or encoded by khipus.

| Folio | Work | Current machine-readable coverage |
|---|---|---|
| E176 | Cachua al Nacimiento (a dúo y a cuatro) | Located; not transcribed |
| E177 | Cachua al Nacimiento (a voz y bajo) | Located; not transcribed |
| E178 | El Congo | Located; not transcribed |
| E179a | Bayle del Chimo | Located; not transcribed |
| E179b | Bayle de Danzantes | Located; not transcribed |
| E180 | Tonada del Chimo | Located; not transcribed |
| E181 | La Lata | Located; not transcribed |
| E182 | La Donosa | Located; not transcribed |
| E183 | El Conejo | Located; not transcribed |
| E184 | La Selosa | Located; not transcribed |
| E185 | El Palomo | Located; not transcribed |
| E186 | Lanchas para baylar | Located; not transcribed |
| E187 | El Diamante | Located; not transcribed |
| E188 | El Tupamaro | Opening 7 measures, violin/bass |
| E189 | El Huicho de Chachapoyas | Located; not transcribed |
| E190 | La Brugita | Located; not transcribed |
| E191a | La Despedida de Guamachuco | Located; not transcribed |
| E191b | El Tuppamaro | Opening 7 measures, violin/bass |
| E192 | Cachua Serranita / El Huicho nuebo | Located; not transcribed |
| E193 | Cachuyta de la montaña / El Vuen Querer | Located; not transcribed |

Folio subdivisions E179a/b and E191a/b follow scholarly descriptions, including [Campana's study](https://ebuah.uah.es/xmlui/bitstream/handle/10017/57091/identidad_campana_QB_2022.pdf?isAllowed=y&sequence=1) and Palmiero; catalog page headings alone omit the second item on each plate.

## Unrelated historical control

**J. S. Bach, BWV 269**, European Baroque chorale, 18th century; exact composition date not established in this project. [music21 corpus source](https://github.com/cuthbertLab/music21/blob/master/music21/corpus/bach/bwv269.mxl), MusicXML compressed file downloaded unchanged. Embedded source credits Margaret Greentree (PDF ©2004, used by permission) and music21/MuseScore encoding (2018). Attribution remains embedded. This source is a descriptive unrelated-music control, not Andean evidence. No general redistribution license is inferred from its historical composition date.

## Pre-Columbian and archaeological evidence: bibliography, not song data

- Joerg Haeberli (1979), *Twelve Nasca Panpipes: A Study*, Ethnomusicology 23(1), 57–74, [DOI 10.2307/851338](https://doi.org/10.2307/851338). Bibliographic lead; full measured tuning tables were not acquired or reanalyzed here. It must not be cited as establishing a universal pentatonic Andean scale.
- [Panpipes as units of cultural analysis and dispersal](https://pmc.ncbi.nlm.nih.gov/articles/PMC10427469/), archaeological and ethnographic material study (2020). A material-culture lead, not a corpus of ancient song events or a khipu decoder.
- [Juliet Wiersema, acoustic analysis project](https://julietwiersema.com/acoustic-analysis/): researcher-reported archaeological sound measurements. Specific vessel frequencies were not imported as ancient melodies.

## Modern traditional evidence: separate source stratum

- [Smithsonian Folkways, Bolivia: Panpipes](https://folkways.si.edu/bolivia-panpipes/world/music/album/smithsonian): traditional panpipe and percussion recordings, including Huayno de Los Kunthuris and Kacharpaya. Performance/recording metadata require full retrieval; not ingested as pre-Columbian music and no protected recordings downloaded.
- [Sikuris de Taypi Ayca–Italaque didactic study (2023)](https://www.scielo.org.bo/scielo.php?pid=S2518-82832023000300031&script=sci_arttext): contemporary ethnomusicological lead for siku/bombo synchronization. No event transcription completed.

## Integrity and licensing

`data/source_manifest.json` records each attempted download, source URL, status, size and hash where successful. `data/raw_inventory.json` hashes every archived raw file outside the nested checkout's Git internals, including error responses labeled as such. Original bytes are never overwritten by scripts. Derived JSON/CSV and visualizations remain separate. Retained modern editions carry their original notices; inspect terms before publishing or redistributing them. This project was kept local and no remote repository was created or uploaded.
