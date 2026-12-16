# Synapse Infra: A Reproducible Workflow for UAV Photogrammetry, Reality Capture and Web3D Dissemination

Marcel Innocentini | ORCID 0009-0006-2409-0946  
Technical note, December 2026 | version 0.6.1  
Zenodo DOI: [10.5281/zenodo.25252196](https://doi.org/10.5281/zenodo.25252196) (published 15 December 2026).  
Source code: https://github.com/AgropixelBrasil/Synapse-Infra-Web3D

## Abstract

An archive-first workflow is demonstrated for recovering PLY meshes, LAS point records, coordinate transformations and per-corner UV textures from five historical UAV photogrammetry projects in Brazil (2024-2025). The source meshes contain 163,223,908 triangles. Spatial vertex clustering produces simplified RGB overviews, while all 2,513,548 records of one independent LAS cloud are retained. Two school meshes are partitioned into 70 textured GLB assets containing all 11,815,862 original triangles. Six selected industrial sectors use a 0.35 m clustering cell. The Three.js viewer supports user-selected spatial detail and on-demand rendering. Across 84 GLB assets, GZIP transfer encoding reduces the geometric payload from 506.32 to 295.71 MiB (41.6%), with exact SHA-256 equality after decompression. Two local automated Chrome tests loaded five overviews and three representative detail sectors without recorded JavaScript exceptions. The workflow demonstrates transferable methods for architectural and cultural heritage digitization; it does not establish survey accuracy, heritage designation, complete industrial detail coverage or automatic distance-based level of detail.

Keywords: UAV photogrammetry; reality capture; Web3D; glTF; point clouds; texture mapping; archival reuse.

## 1. Scope

Existing reality-capture archives retain geometry, textures and coordinate transformations even when original processing software is unavailable on the target device. This work addresses downstream conversion and dissemination, not new image acquisition, camera calibration or reconstruction.

## 2. Methods

Source PLY meshes, LAS records, TIFF atlases and transformation metadata were recovered from historical archives. Display coordinates were centered and oriented using project transformations and an approximate east/up/south frame. Overview meshes used spatial clustering of vertices with averaged RGB and position; collapsed and duplicate triangles were removed. Dercy LAS retains every source record. UAUBE and Intelli point representations are samples of mesh vertices, not independent point clouds. Original school triangles were partitioned by spatial sector, retaining per-corner UV and source geometry. Atlas images were JPEG encoded at up to 4096 pixels per side. Intelli detail covers six selected sectors at a 0.35 m clustering parameter.

## 3. Results

| Site | Source triangles | Overview triangles | Detail GLBs |
|---|---:|---:|---:|
| EMEF Dercy Celia Seixas Ferrari | 7,154,892 | 1,202,596 | 39 |
| EMEB Jose Luiz Parreira (Dada) | 4,660,970 | 1,138,493 | 31 |
| IVAS - Instituto Vincenzo A. Spedicato | 16,359,332 | 1,687,286 | 0 |
| Grupo Intelli | 118,835,273 | 200,696 | 6 |
| CONAB - UA Uberaba | 16,213,441 | 1,114,366 | 0 |

The source total is 163,223,908 triangles. The viewer distribution comprises eight overview/point representations and 76 detail GLB assets. The two school detail sets retain all 11,815,862 triangles. Intelli sectors contain 1,899,377 simplified triangles.

HTTP GZIP transfer encoding reduces the GLB payload from 530,916,684 bytes to 310,073,890 bytes (41.6%). The uncompressed and decompressed streams match by SHA-256 for all 84 files. This is a bandwidth result, not a decoded memory reduction.

## 4. Validation

Structural checks covered finite positions and UV coordinates, valid triangle indices, texture references and complete face counts for the two textured school sets. Texture V-axis orientation was checked against source vertex RGB. Two Chrome smoke tests used a local HTTP server and a separate browser profile with software WebGL. Each exercised five overviews and three representative detail sectors; no JavaScript exceptions were recorded. These tests are functional evidence, not cross-device benchmarks.

A real-data regression of the parameterized conversion CLI reproduced the full Dercy LAS, the Dada RGB overview, and all 31 Dada textured GLB parts plus their JPEG atlas. All 34 regenerated files matched their previous SHA-256 hashes exactly. This test used the existing Windows/QGIS Python environment; independent clean-environment and cross-platform tests remain outstanding.

## 5. Limitations

Clustering cell size is not GSD or positional accuracy. Original reconstruction quality, absolute survey accuracy, ground control and calibration records were not independently audited. Detail selection is manual, not automatic distance-based LOD. Industrial sectors do not provide full-site detail coverage. Sites are not claimed to be designated cultural heritage objects. Public hosting, network performance and mobile testing remain pending. The source-code repository is public; the scientific documentation was published on Zenodo on 15 December 2026.

## 6. Availability

The local distribution includes a pinned renderer, catalog, manifests, compression hashes and deployment instructions. The public source-code repository separates viewer code and documentation from original surveys. The scientific documentation and author-owned portfolio materials are licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Original software remains all rights reserved; third-party dependencies retain their own licenses. No original survey redistribution rights are assigned by this note. A parameterized conversion CLI for the inspected archive and LAS layouts is included. Real-data regression was conducted on the Dercy LAS and Dada mesh; clean-environment, cross-platform and specialized industrial sector selection tests remain pending.


## Post-publication deployment update (16 December 2026)

The Web3D demonstration is now available at https://infra.agropixel.com.br/. The deployed distribution passed 198/198 SHA-256 integrity checks and HTTPS delivery of the representative compressed GLB was verified against its original uncompressed bytes. This update documents availability after the original Zenodo deposit; it does not change the deposited scientific record or its stated limitations.
