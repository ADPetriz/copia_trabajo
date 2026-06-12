# 🌿 iNaturalist Research-grade Observations

### ℹ️ Información General
* **Institución proveedora:** iNaturalist.
* **Cantidad de registros:** 1.229.610.
* **Codificación:** UTF-8.
* **Separador de campos:** `,` (Coma).
* **Licencia:** Creative Commons Attribution-NonCommercial License.

### 🌍 Cobertura
* **Geográfica:** * **Oeste:** 0.0 | **Este:** -1.6763806343078613e-07.
    * **Norte:** 89.99999995809048 | **Sur:** 84.41305601969361.
* **Temporal:** * **Inicio:** 17 de septiembre de 1768.
    * **Fin:** 16 de febrero de 2026.

### 📂 Estructura del Dataset
| Archivo | Propósito |
| :--- | :--- |
| **`eml.xml`** | Descripción general del dataset, licencia y área de cobertura. |
| **`meta.xml`** | Descripción de los archivos y formatos del dataset. |
| **`media.csv`** | Metadatos sobre recursos multimedia (imágenes, video, audio). |
| **`observations.csv`** | Existencia de un organismo en un lugar y momento particular. |
| **`dna_derived_data.csv`** | Extensión para capturar información relacionada con el ADN. |

### 📑 Descripción Completa de Atributos
1. **`occurrenceID`**: Identificador único para la ocurrencia.
2. **`basisOfRecord`**: Naturaleza específica del registro.
3. **`modified`**: Fecha de última modificación del recurso.
4. **`institutionCode`**: Código de la institución custodia.
5. **`collectionCode`**: Identificador de la colección.
6. **`datasetName`**: Nombre del conjunto de datos.
7. **`informationWithheld`**: Información adicional no compartida en el registro.
8. **`catalogNumber`**: Identificador único dentro de la colección.
9. **`references`**: Recurso relacionado referenciado.
10. **`occurrenceRemarks`**: Comentarios sobre la ocurrencia.
11. **`recordedBy`**: Personas responsables del registro original.
12. **`recordedByID`**: Identificador único global del registrador.
13. **`identifiedBy`**: Personas que asignaron el taxón.
14. **`identifiedByID`**: Identificador global único del identificador.
15. **`captive_cultivated`**: Si el organismo existe por intervención humana directa.
16. **`eventDate`**: Fecha y hora del evento de observación.
17. **`eventTime`**: Hora o intervalo del evento.
18. **`verbatimEventDate`**: Representación original de la fecha.
19. **`verbatimLocality`**: Descripción original del lugar.
20. **`decimalLatitude`**: Latitud geográfica en grados decimales.
21. **`decimalLongitude`**: Longitud geográfica en grados decimales.
22. **`coordinateUncertaintyInMeters`**: Incertidumbre horizontal en metros.
23. **`geodeticDatum`**: Sistema de referencia espacial para las coordenadas.
24. **`countryCode`**: Código estándar del país.
25. **`stateProvince`**: Región administrativa menor al país.
26. **`identificationID`**: Identificador de la identificación taxonómica.
27. **`dateIdentified`**: Fecha de la identificación.
28. **`identificationRemarks`**: Comentarios sobre la identificación.
29. **`taxonID`**: Identificador del conjunto de información taxonómica.
30. **`scientificName`**: Nombre científico completo con autoría y fecha.
31. **`taxonRank`**: Rango taxonómico del nombre más específico.
32. **`kingdom`**: Nombre científico del reino.
33. **`phylum`**: Nombre científico del filo o división.
34. **`class`**: Nombre científico de la clase.
35. **`order`**: Nombre científico del orden.
36. **`family`**: Nombre científico de la familia.
37. **`genus`**: Nombre científico del género.
38. **`license`**: Documento legal de permiso de uso.
39. **`rightsHolder`**: Organización que gestiona los derechos.
40. **`nick`**: Apodo corto informal del agente (identificador de login).
41. **`publishingCountry`**: Código de país de la organización publicadora.
42. **`projectId`**: Identificador del proyecto.
43. **`sex`**: Sexo biológico del individuo.
44. **`lifeStage`**: Etapa de vida al momento del registro.
45. **`reproductiveCondition`**: Condición reproductiva del individuo.
46. **`vitality`**: Indica si el organismo estaba vivo o muerto.
47. **`dynamicProperties`**: Lista de mediciones o hechos adicionales.