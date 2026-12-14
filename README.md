# chill-oldies

Música antigua de **dominio público** para el botón «Oldies en otra habitación» del modo Chill de Nightcore Studio
(y de la futura app Chill). / *Public-domain oldies for the «Oldies in another room» button of Chill.*

## Regla de entrada / Admission rule

Una pista solo entra si **la grabación y la composición están libres a la vez** y queda la prueba en `catalog.json`:

| Qué | Cuándo está libre (criterio prudente) |
|---|---|
| Composición | Autor fallecido hace más de 80 años (España), **siempre** (aunque la fuente la marque como dominio público, eso suele valer solo para EE. UU.) |
| Grabación | Publicada antes de 1963 (UE) **o** marcada CC0 / Public Domain Mark por su fuente |

**O bien** la ha liberado su propio autor con **CC0** o **CC BY** (vale en todo el mundo, también en España, aunque el
autor viva). Con CC BY la app muestra siempre el crédito. **No entran** licencias NC (no comercial), ND (sin obras
derivadas: le aplicamos el efecto de habitación) ni SA.

Ante la duda, **no entra**. Cada entrada guarda fuente, licencia, enlace y fecha de comprobación.

## Estructura

- `catalog.json`: lista de pistas (`id`, `title`, `composer`, `composer_died`, `performer`, `recorded`, `source_url`,
  `license`, `license_url`, `checked`, `file`, `bytes`, `secs`).
- `tracks/<id>.mp3`: audio (máx. 15 MB por archivo para que jsDelivr lo sirva).
- `tools/candidatos.tsv` + `tools/add_batch.py`: primera tanda de 31 candidatas; cada una pasa la comprobación al añadirse.
- `tools/candidatos_cc.tsv` + `tools/add_local.py`: segunda tanda (CC BY de sus autores); se descargan a mano en `entrada/` desde su página, donde se comprueba la licencia.
- `tools/add_track.py`: añade una pista desde Internet Archive comprobando su licencia y la convierte con FFmpeg.

## Cómo se sirve

`https://cdn.jsdelivr.net/gh/z115666/chill-oldies@main/catalog.json` y `.../tracks/<id>.mp3` (CDN gratuito con CORS).

## Licencia del repositorio

Las grabaciones están en dominio público según su ficha. Los textos y scripts de este repositorio:
© 2026 Alberto (z115666), CC0 1.0.
