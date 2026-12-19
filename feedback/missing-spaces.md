# Missing spaces in `_posts/` descriptions and abstracts

Proposed by `scripts/findMissingSpaces.py` (dry run: nothing was changed).
Both parts of a split must be dictionary words that occur at least
2 times standalone in the corpus; suffix and prefix look-alikes
are excluded. Review before applying.

## A. Merged lowercase words (dictionary split proposed)

None found.

## B1. Merged words starting lowercase (camelCase)

- `aBioHackathon` -> `a Bio Hackathon` (1 x)
  - 2022-11-30-ueqkj.markdown (abstract): "...queries and some simple HTML output that can be embedded in aBioHackathon website."

- `andCollaboration` -> `and Collaboration` (1 x)
  - 2025-12-19-cy65w.markdown (abstract): "...typing Experiments, and Increasing Plant Data Accessibility andCollaboration with FAIDARE."

- `biocViews` -> `bioc Views` (3 x)
  - 2025-04-08-dsgnw.markdown (abstract): "...ysis tools. Short-term goals include mapping Bioconductor’s biocViews controlled vocabulary to EDAM concepts, developing a set of..."

- `compliantISA` -> `compliant ISA` (1 x)
  - 2025-12-19-cy65w.markdown (abstract): "...s by extending Schema.org, Enabling easy creation of MIAPPE-compliantISA metadata for Plant Phenotyping Experiments, and Increasing ..."

- `existingRDF` -> `existing RDF` (1 x)
  - 2024-12-11-fd6we.markdown (abstract): "...ors have been proposed. These tools are designed to analyze existingRDF content and generate shapes that conform with the underlyin..."

- `forBioHackathons` -> `for Bio Hackathons` (2 x)
  - 2022-11-30-ueqkj.markdown (description): "biohackrxiv.org is a scholarly publication service forBioHackathons and Codefests where papers are generated from Markdowntempl..."

- `increasingFAIR` -> `increasing FAIR` (2 x)
  - 2025-12-19-cy65w.markdown (description): "...NBI BioHackathon 2023, we here report about our progress on increasingFAIR-compliance in agrosystem sciences and plant phenomics."
  - 2025-12-19-cy65w.markdown (abstract): "...NBI BioHackathon 2023, we here report about our progress on increasingFAIR-compliance in agrosystem sciences and plant phenomics. Thro..."

- `jPOSTdb` -> `j POS Tdb` (1 x)
  - 2026-10-21-76thg.markdown (abstract): "...a and metadata among the repository, reanalysis system, and jPOSTdb. The workflow uses detailed Journal of Proteome Data and Me..."

- `mTeSS` -> `m Te SS` (1 x)
  - 2026-01-26-un6cd.markdown (abstract): "...readable manner. We demonstrated content federation via the mTeSS-X platform, enabling cross-instance exchange and preparing ..."

- `maSMPs` -> `ma SM Ps` (1 x)
  - 2024-03-19-t94g8.markdown (abstract): "...rious related initiatives such as OpenEBench, FAIR4RS, RDA, maSMPs, among others. The outcomes of the BioHackathon project are..."

- `microGalaxy` -> `micro Galaxy` (3 x)
  - 2024-04-02-qjbxc.markdown (abstract): "...M) available for Galaxy tools in a specific community (e.g. microGalaxy, imaging). In addition, we also describe an annotation fram..."
  - 2024-04-30-s7tru.markdown (abstract): "...ted that many tools lack EDAM annotations. An effort of the microGalaxy community was started to update 50+ microbial-related Galax..."

- `minSCe` -> `min S Ce` (1 x)
  - 2024-08-29-wr93q.markdown (abstract): "...a minimum information standard for single-cell experiments, minSCe (Minimum Information about a Single-Cell Experiment),has be..."

- `mzTab` -> `mz Tab` (1 x)
  - 2026-10-21-76thg.markdown (abstract): "...y of MB-POST with the MetabolomicsHub common data model and mzTab-M. This analysis identified requirements for controlled-voc..."

- `ntNet` -> `nt Net` (4 x)
  - 2022-05-16-em3rk.markdown (abstract): "...lly operating citizen science platforms, iNaturalist and Pl@ntNet. Images from iNaturalist observations of the target species..."

- `paRao` -> `pa Rao` (4 x)
  - 2024-06-08-pqfws.markdown (abstract): "... Dynamic Time Warping (TWDTW) to the package's pre-existing paRao() function for the calculation of parametric Rao's Quadrati..."

- `proTES` -> `pro TES` (1 x)
  - 2026-12-16-7g24f.markdown (abstract): "...ete execution path: user request, task dispatch through the proTES gateway, execution on a federated Node, and interactive res..."

- `rAPOBEC` -> `r APOBEC` (1 x)
  - 2023-07-13-zytkj.markdown (abstract): "...estimations were applied to the RNA off-target data for BE4-rAPOBEC1 and BE4-RrA3F, satisfactory determination results were obt..."

- `scOnco` -> `sc Onco` (1 x)
  - 2026-12-03-z6pmg.markdown (abstract): "...for SV-derived neoantigen discovery from tumor–normal data, scOnco-scorer benchmarks single-cell copy-number callers across tu..."

- `sheXer` -> `she Xer` (1 x)
  - 2025-05-17-ptmg5.markdown (abstract): ".... We explored tools such as VoID-generator, RDF-config, and sheXer for data schema extraction and the integration of RDF Porta..."

- `theGalaxy` -> `the Galaxy` (1 x)
  - 2025-03-13-hbw6m.markdown (abstract): "...evements, this year’s work aimed to exploit and demonstrate theGalaxy platform’s full potential to address the needs of the image..."

- `theNo` -> `the No` (1 x)
  - 2022-05-25-ybnx9.markdown (abstract): "...ARRIVE versions 1.0 and 2.0. This work was conducted during theNo-Budget Science Hack Week 2021 event, an extended hackathon ..."

- `thisBioHackathon` -> `this Bio Hackathon` (1 x)
  - 2024-08-29-wr93q.markdown (abstract): "...rchers to understand and recreate annotated experiments. In thisBioHackathon Europe project, we propose to expand biological, experiment..."

- `tidyAnnData` -> `tidy Ann Data` (1 x)
  - 2026-07-08-cd9s6.markdown (abstract): "...gthen this ecosystem across four areas. First, we introduce tidyAnnData, a new package that expands interoperability between the ti..."

- `tidySingleCellExperiment` -> `tidy Single Cell Experiment` (1 x)
  - 2026-07-08-cd9s6.markdown (abstract): "...tation by producing a comprehensive and stable vignette for tidySingleCellExperiment covering typical single-cell analysis workflows. Together, ..."

## B2. CamelCase tokens starting uppercase (probably brand names,
check for BioHackathonEurope-like merges only)

- `BacDive` -> `Bac Dive` — 2024-09-05-qxpn8.markdown
- `BioBlitz` -> `Bio Blitz` — 2025-02-07-5ue2s.markdown
- `BioChatter` -> `Bio Chatter` — 2025-03-11-m7xr6.markdown, 2026-04-14-x5v6b.markdown
- `BioCypher` -> `Bio Cypher` — 2025-03-11-m7xr6.markdown
- `BioDataFuse` -> `Bio Data Fuse` — 2023-12-02-mhsqp.markdown, 2025-05-17-ptmg5.markdown
- `BioHackCloud` -> `Bio Hack Cloud` — 2026-12-16-7g24f.markdown
- `BioHackathon` -> `Bio Hackathon` — 2020-04-07-8qdse.markdown, 2020-05-14-b4zkp.markdown, 2020-05-14-xt7gw.markdown, 2020-07-13-esrc9.markdown, 2020-12-06-9mnkb.markdown, 2021-04-02-wu9et.markdown, 2021-06-22-v3jct.markdown, 2021-08-10-3dxhg.markdown, 2021-09-30-gbt8p.markdown, 2021-12-16-cuvqw.markdown, 2022-09-27-wd3bu.markdown, 2022-11-12-p85m9.markdown, 2022-11-30-ueqkj.markdown, 2022-12-20-c724r.markdown, 2023-02-03-6rjvc.markdown, 2023-02-10-94e6h.markdown, 2023-02-16-79kje.markdown, 2023-02-23-mwk9f.markdown, 2023-04-06-ekhdw.markdown, 2023-07-12-4uskb.markdown, 2023-07-22-q4zgx.markdown, 2023-07-30-24jst.markdown, 2023-09-14-ghzcx.markdown, 2023-10-26-spf3q.markdown, 2024-01-03-rq2da.markdown, 2024-01-10-gmk2h.markdown, 2024-01-20-8kuzr.markdown, 2024-01-31-yxunp.markdown, 2024-02-12-fy49g.markdown, 2024-02-22-qvftj.markdown, 2024-03-19-t94g8.markdown, 2024-04-02-qjbxc.markdown, 2024-04-08-w8dsz.markdown, 2024-04-30-s7tru.markdown, 2024-08-31-6qrau.markdown, 2024-08-31-fyj7z.markdown, 2024-12-11-b4j7y.markdown, 2024-12-11-fd6we.markdown, 2024-12-18-7dux8.markdown, 2025-01-06-3x274.markdown, 2025-02-02-x9d6b.markdown, 2025-02-03-dch6w.markdown, 2025-02-07-5ue2s.markdown, 2025-02-07-gzyxq.markdown, 2025-03-13-hbw6m.markdown, 2025-04-03-c8jw6.markdown, 2025-04-08-dsgnw.markdown, 2025-05-04-chbsj.markdown, 2025-05-17-ptmg5.markdown, 2025-06-11-etp3g.markdown, 2025-09-30-8kap3.markdown, 2025-09-30-9jau6.markdown, 2025-09-30-qd5sz.markdown, 2025-10-12-pza7v.markdown, 2025-10-21-4f763.markdown, 2025-10-24-7s6da.markdown, 2025-11-26-xvrud.markdown, 2025-12-16-zah28.markdown, 2025-12-19-cy65w.markdown, 2026-01-06-m37f2.markdown, 2026-01-22-2jgk4.markdown, 2026-03-13-ey4c5.markdown, 2026-03-31-tsxby.markdown, 2026-04-13-qy4td.markdown, 2026-04-14-x5v6b.markdown, 2026-08-27-9mj78.markdown, 2026-09-18-36g4c.markdown, 2026-09-18-dqm3j.markdown, 2026-09-18-su8kx.markdown, 2026-09-19-7egfm.markdown, 2026-09-20-p87z6.markdown, 2026-09-20-t25ng.markdown, 2026-09-25-xev4p.markdown, 2026-10-10-hm9fn.markdown, 2026-10-13-vxgka.markdown, 2026-10-16-kxqb7.markdown, 2026-10-21-76thg.markdown, 2026-12-08-4nya5.markdown
- `BioHackathonEurope` -> `Bio Hackathon Europe` — 2026-12-16-7g24f.markdown
- `BioHackathons` -> `Bio Hackathons` — 2021-08-10-3dxhg.markdown, 2022-11-17-n7qku.markdown, 2022-11-30-ueqkj.markdown, 2024-02-22-qvftj.markdown
- `BioHacking` -> `Bio Hacking` — 2022-11-26-ep3xh.markdown
- `BioImage` -> `Bio Image` — 2026-03-31-tsxby.markdown
- `BioSample` -> `Bio Sample` — 2026-10-10-hm9fn.markdown
- `BioVisionCenter` -> `Bio Vision Center` — 2025-03-14-5uhwz.markdown
- `BiocCheck` -> `Bioc Check` — 2026-06-19-ywsmq.markdown
- `BiocExecute` -> `Bioc Execute` — 2026-06-19-ywsmq.markdown
- `ClassiGraph` -> `Classi Graph` — 2025-11-26-g4rk2.markdown
- `DataFeed` -> `Data Feed` — 2022-11-26-7f95d.markdown
- `DataFeeds` -> `Data Feeds` — 2022-11-26-7f95d.markdown
- `DataHub` -> `Data Hub` — 2023-02-23-mwk9f.markdown
- `DataPLANT` -> `Data PLANT` — 2023-04-06-ekhdw.markdown
- `DataPlant` -> `Data Plant` — 2025-03-11-83apv.markdown
- `DisProt` -> `Dis Prot` — 2021-06-22-v3jct.markdown
- `DrugCentral` -> `Drug Central` — 2025-06-30-vtq5f.markdown
- `EasyBuild` -> `Easy Build` — 2023-01-28-vn4dx.markdown
- `EasyGiraffe` -> `Easy Giraffe` — 2025-11-26-g4rk2.markdown
- `EuroBioc` -> `Euro Bioc` — 2026-06-15-acxky.markdown, 2026-07-08-cd9s6.markdown
- `FoldbackHunters` -> `Foldback Hunters` — 2026-12-03-z6pmg.markdown
- `GlyCosmos` -> `Gly Cosmos` — 2023-07-04-mq54k.markdown
- `GlyTouCan` -> `Gly Tou Can` — 2023-07-04-mq54k.markdown
- `GridEngine` -> `Grid Engine` — 2024-08-31-6qrau.markdown
- `IsoChimp` -> `Iso Chimp` — 2026-12-03-z6pmg.markdown
- `JupyterLab` -> `Jupyter Lab` — 2026-12-16-7g24f.markdown
- `MappingSet` -> `Mapping Set` — 2026-06-16-auhzg.markdown
- `MarpolBase` -> `Marpol Base` — 2026-09-20-t25ng.markdown, 2026-09-25-xev4p.markdown
- `McNutt` -> `Mc Nutt` — 2026-10-13-vxgka.markdown
- `MediaDive` -> `Media Dive` — 2024-09-05-qxpn8.markdown
- `MetabolomicsHub` -> `Metabolomics Hub` — 2026-10-21-76thg.markdown
- `MiCoReCa` -> `Mi Co Re Ca` — 2025-12-31-jfpsx.markdown
- `MoDALIA` -> `Mo DALIA` — 2026-01-26-un6cd.markdown
- `MolSpecView` -> `Mol Spec View` — 2025-11-26-xvrud.markdown
- `OncoMatch` -> `Onco Match` — 2025-06-30-vtq5f.markdown
- `PathLift` -> `Path Lift` — 2026-09-19-7egfm.markdown
- `PathVisio` -> `Path Visio` — 2023-07-12-4uskb.markdown, 2023-10-26-spf3q.markdown, 2026-01-06-m37f2.markdown
- `PlantMetWiki` -> `Plant Met Wiki` — 2026-12-08-4nya5.markdown
- `PubCase` -> `Pub Case` — 2026-09-20-t25ng.markdown
- `PubCaseFinder` -> `Pub Case Finder` — 2026-09-20-t25ng.markdown, 2026-10-16-kxqb7.markdown
- `PubDictionaries` -> `Pub Dictionaries` — 2020-12-25-gzfa8.markdown
- `SciLifeLab` -> `Sci Life Lab` — 2026-08-14-u3fnh.markdown
- `SimpleBiocContainer` -> `Simple Bioc Container` — 2026-06-15-acxky.markdown
- `SoMosaic` -> `So Mosaic` — 2026-12-03-z6pmg.markdown
- `SpatialData` -> `Spatial Data` — 2024-06-25-uf7d3.markdown, 2024-12-20-8ck3e.markdown, 2026-06-07-s6bph.markdown
- `StreamFlow` -> `Stream Flow` — 2024-03-28-7f94w.markdown
- `SwissLipids` -> `Swiss Lipids` — 2026-09-20-t25ng.markdown
- `TogoEx` -> `Togo Ex` — 2020-07-13-esrc9.markdown
- `TogoMedium` -> `Togo Medium` — 2024-09-05-qxpn8.markdown
- `TogoVar` -> `Togo Var` — 2024-01-20-8kuzr.markdown
- `UniProt` -> `Uni Prot` — 2023-07-04-mq54k.markdown, 2024-12-11-fd6we.markdown
- `UniScore` -> `Uni Score` — 2026-10-21-76thg.markdown
- `WikiBlitz` -> `Wiki Blitz` — 2025-02-07-5ue2s.markdown, 2025-10-24-7s6da.markdown
- `WildChat` -> `Wild Chat` — 2024-12-11-n43qx.markdown
- `WorkflowHub` -> `Workflow Hub` — 2023-02-16-79kje.markdown, 2024-03-28-7f94w.markdown, 2025-09-30-qd5sz.markdown, 2025-12-31-jfpsx.markdown
- `ZebraSeek` -> `Zebra Seek` — 2026-10-16-kxqb7.markdown

## C. Missing space after punctuation

None found.


