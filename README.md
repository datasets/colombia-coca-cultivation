Colombia had 261,000 hectares planted with coca at the end of 2024, more than five times the 48,000 of 2013 and the most since national surveys began in 2001. Coca is the plant that cocaine is made from. This dataset gives the area planted in 319 municipalities and districts, the 24 departments they belong to, and the whole country, every year from 2001 to 2024.

## What stands out

- **Two municipalities now have more coca than the whole country did in 2013**: Tumaco, on the Pacific coast, with 31,000 hectares, and Tibú, on the Venezuelan border, with 26,000.
- **Ten municipalities have 47% of the coca.** Some coca was found in 180 municipalities and districts in 2024, fewer than the 203 of 2013.
- **Four departments account for 82% of the rise since 2013**: Nariño (up 61,000 hectares), Norte de Santander (42,000), Putumayo (37,000) and Cauca (34,000).
- **Before that, planting had fallen by about two thirds**, from 137,000 hectares in 2001 to 48,000 in 2013, even though small fields were added to the count in 2010. The growing has moved too: Guaviare had 24,000 hectares in 2001 and 5,000 in 2024.

## Data

- `data/national.csv`: hectares, and the number of municipalities and departments with coca, by year.
- `data/departments.csv`: the same by department, with each one's share of the national total.
- `data/municipalities.csv`: hectares by municipality, with official codes.

Department and national totals are our sums of the municipality figures.

## Caveats

- **Area planted, not cocaine produced.** The figures estimate the coca standing on 31 December, so they do not show how much was harvested or cleared during the year.
- **Fields under about 0.25 hectares are counted only from 2010.** The `small_fields` column marks the change. For 2009, the UN's figure rose from [68,000 to 73,000 hectares](https://www.unodc.org/documents/data-and-analysis/WDR2011/The_coca-cocaine_market.pdf) once they were included; the ministry's file keeps 68,000.
- **2001 is lower here than first published**: 137,000 hectares, against [145,000 in the UN's survey](https://www.unodc.org/documents/publications/colombia_coca_report_2003-09-25_www.pdf), which was dated 1 November 2001. Totals for 2010 to 2024 match the UN's [latest report](https://www.unodc.org/rocol/uploads/documents/2026/InformeCC2024/Monitoreo_de_Cultivos_de_Coca_2024.pdf).
- **A blank means the source gives no figure.** It never records a zero.
- **United States estimates differ**: [245,000 hectares for 2020](https://bidenwhitehouse.archives.gov/ondcp/briefing-room/2021/07/16/ondcp-releases-data-on-coca-cultivation-and-potential-cocaine-production-in-the-andean-region), against 143,000 here.
- **The 2015 line on the chart** is the [order of 29 May 2015](https://cancilleria.gov.co/normograma/compilacion/docs/resolucion_cnestupefacientes_0006_2015.htm) to suspend aerial spraying with glyphosate. It was repealed in August 2026, which does not by itself restart the spraying.

## Source and licence

Fuente: Portal de Datos Abiertos [www.datos.gov.co](https://www.datos.gov.co/d/acs4-3wgp). Colombian Ministry of Justice, *Detección de Cultivos de Coca (hectáreas)*, last updated 8 July 2026, from the satellite monitoring of the UN Office on Drugs and Crime (SIMCI). Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and so is this copy: credit the source and share adaptations under the same licence. We reshaped the table and added the totals, counts and shares.

## Upkeep

Updated annually, when the ministry adds a year. The 2024 figures came in mid-2026, 20 months after the ones before. That report leaves out the usual estimate of cocaine made, because its method is under review; the area figures stand. A job checks each month, rebuilds the files with `python3 scripts/build.py`, tests them and saves any change.
