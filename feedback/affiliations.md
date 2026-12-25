# Affiliations in BioHackrXiv preprints: possible problems

Written on 2026-12-25 for the [BioHackrXiv index](https://index.biohackrxiv.org). The affiliations that `scripts/updateAffiliations.py` added to 115 preprints in the index, taken from the YAML header of their Markdown source (paper.md), are compared with the first pages of the PDF, for 1075 authors. The ROR identifiers are compared with the names in the [ROR registry](https://ror.org). For 26 of the 115 preprints something unexpected was found, and for one more preprint no affiliation was added. Most affiliations match. Numbers in parentheses after an affiliation are the numbers used in the preprint.

## Affiliations that differ between the index and the PDF

The index has what paper.md says; the PDF says something else.

5 preprints.

* [Improving Metadata Collection and Aggregation in Plant Phenotyping Experiments with MIAPPE Wizard and DataPLANT](https://index.biohackrxiv.org/2023/04/06/ekhdw.html) (ekhdw)
  * Oliver Maus in the index: RPTU Kaiserslautern-Landau (4), in the PDF: Leibniz Institute for Plant Genetics and Crop Plant Research (IPK) Gatersleben (1)
* [Ontologies for single-cell experiments](https://index.biohackrxiv.org/2024/08/29/wr93q.html) (wr93q)
  * Hannah Dörpholz in the index: Forschungszentrum Jülich, in the PDF: Forschungszentrum Jülich (1) and Heinrich Heine University Düsseldorf (2)
  * The list of affiliations is numbered differently, and the names of the affiliations in Jülich and Slovenia are written differently. The paper.md is probably from another version than the PDF
* [Development of FAIR image analysis workflows and training in Galaxy](https://index.biohackrxiv.org/2025/03/13/hbw6m.html) (hbw6m_v1)
  * Diana Chiang in the index: University of Freiburg (3), in the PDF: Heidelberg University (1)
* [A Standards-Compliant, Multi-Modal Platform for Offline Access to SRA Metadata](https://index.biohackrxiv.org/2025/09/30/9jau6.html) (9jau6_v1)
  * Kozo Nishida in the index: RIKEN Center for Biosystems Dynamics Research and Tokyo University of Agriculture and Technology, in the PDF: RIKEN Center for Integrative Medical Sciences (1) and Tokyo University of Agriculture and Technology (2)
* [MCP server tools with RDF shapes](https://index.biohackrxiv.org/2025/12/16/8qeh5.html) (8qeh5_v1)
  * Julia Koblitz in the index: Amsterdam University Medical Center (3), in the PDF: University of Oviedo (1). Both may be wrong: the affiliation is Leibniz Institute DSMZ in 5ue2s, 7s6da, pza7v and mhvbs

## Authors without affiliation in the index

No affiliation was added for these authors, because the name in the index differs from the name in paper.md, or because paper.md has no (valid) affiliation for them.

6 preprints.

* [Enhancement and Reusage of Biomedical Knowledge Graph Subsets](https://index.biohackrxiv.org/2022/11/17/n7qku.html) (n7qku)
  * Adriana Carolina González Cavazos: Carolina González-Cavazos in the PDF, with Scripps Research Institute (2)
  * Nils Hofmann: Nils Hoffmann in the PDF, with Forschungszentrum Juelich (6)
  * Eric Prud'hommeaux is not an author in the PDF
* [An evaluation of EDAM coverage in the Tools Ecosystem and prototype integration of Galaxy and WorkflowHub systems](https://index.biohackrxiv.org/2023/02/16/79kje.html) (79kje)
  * Jennifer Rugaard Bregndahl Jensen and Hans Ienasescu: Institut Français de Bioinformatique (1) in the PDF, none in paper.md. The PDF also lists the Technical University of Denmark (7), which no author has; this may be the intended affiliation
* [BioHackEU22 Report: Enhancing Research Data Management in Galaxy and Data Stewardship Wizard by utilising RO-Crates](https://index.biohackrxiv.org/2023/07/30/24jst.html) (24jst)
  * Simone Leo: number 5 in the PDF, but the list of affiliations is broken in paper.md and in the PDF. Number 5 is probably the Center for Advanced Studies, Research and Development in Sardinia (CRS4)
* [INTOXICOM Workshop Report: FAIRification of Toxicological Research Output: Leveraging ELIXIR Resources](https://index.biohackrxiv.org/2024/11/05/un2rw.html) (un2rw)
  * Ozan Çınar: Ozan Cinar in the PDF, with Maastricht University (1)
* [1st SpatialData Developer Workshop](https://index.biohackrxiv.org/2024/12/20/8ck3e.html) (8ck3e)
  * Estella Yixing Dong: Yixing E. Dong in the PDF, with CHUV, Lausanne (12)
  * Miguel Ibarra: Miguel A. Ibarra-Arellano in the PDF, with Institute for Computational Biomedicine, Heidelberg (11)
  * Louise Deconick: Louise Deconinck in the PDF, with Ghent University (8), VIB-UGent Center for Inflammation Research (9) and VIB Center for AI and Computational Biology (10)
* [AI for Computational Biology: Highlights from the first BioAI Hackathon at University of Warsaw](https://index.biohackrxiv.org/2025/07/03/vbw4t.html) (vbw4t_v1)
  * Asha Ajithakumari Sobhanakumar (11) and Gobikrishnan Subramaniam (12): these numbers are not in the list of affiliations, neither in paper.md nor in the PDF

## ROR identifiers of another organization

The identifiers are valid, but the ROR registry has another organization for them than the name of the affiliation. They come from paper.md.

5 preprints.

* [2024 OME-NGFF workflows hackathon](https://index.biohackrxiv.org/2025/03/14/5uhwz.html) (5uhwz_v2)
  * VIB Bio Imaging Core (22) has [05yn67m85](https://ror.org/05yn67m85), which is the VIB Single Cell Core. No identifier for the Bio Imaging Core was found
  * Heidelberg University, Heidelberg, Germany (33) has [04rcqnp59](https://ror.org/04rcqnp59), which is Heidelberg University in Tiffin, Ohio, USA. Expected: [038t36y30](https://ror.org/038t36y30)
* [An assessment of Croissant ML metadata descriptors for AI-ready datasets](https://index.biohackrxiv.org/2025/04/02/4sgdq.html) (4sgdq_v1)
  * Swiss Institute of Bioinformatics (1) has [00xmqmx64](https://ror.org/00xmqmx64), which is Senckenberg. Expected: [002n09z45](https://ror.org/002n09z45)
* [DBCLS BioHackathon 2025 report on the WikiBlitz](https://index.biohackrxiv.org/2025/10/24/7s6da.html) (7s6da_v1)
  * Database Center for Life Science (2) has [044rwnt51](https://ror.org/044rwnt51), which is ELIXIR. Expected: [018q2r417](https://ror.org/018q2r417)
* [INTOXICOM Workshop Report: Advancing FAIR toxicology research output across Europe: ELIXIR & FAIRsharing studies](https://index.biohackrxiv.org/2026/05/01/64dfv.html) (64dfv_v1)
  * The Netherlands Organisation for Applied Scientific Research (12) has [03angcq70](https://ror.org/03angcq70), which is the University of Birmingham. Expected: [01bnjb948](https://ror.org/01bnjb948)
  * University of Bradford (13) has [03angcq70](https://ror.org/03angcq70), which is the University of Birmingham. Expected: [00vs8d940](https://ror.org/00vs8d940)
* [Building InterMine databases from RDF Portal](https://index.biohackrxiv.org/2026/09/18/dqm3j.html) (dqm3j_v1)
  * National Institute of Genetics, Chiba (2) has [018q2r417](https://ror.org/018q2r417), which is the Database Center for Life Science. Expected, if the name is right: [02xg1m795](https://ror.org/02xg1m795)

## Affiliations that are notes, or have markup

Notes about the authors are in the list of affiliations, or the name of an affiliation has markup that should not be shown.

5 preprints.

* [Genome Annotation and Other Post-Assembly Workflows for the Tree of Life](https://index.biohackrxiv.org/2024/02/12/fy49g.html) (fy49g)
  * Notes: a, b and c (who attended the BioHackathon in person or remotely, or contributed afterwards)
* [How to increase the findability, visibility, and impact of Galaxy tools for your scientific community](https://index.biohackrxiv.org/2024/04/02/qjbxc.html) (qjbxc)
  * Note: a (These authors contributed equally to this work)
* [INTOXICOM Workshop Report: FAIRification of Toxicological Research Output: Leveraging ELIXIR Resources](https://index.biohackrxiv.org/2024/11/05/un2rw.html) (un2rw)
  * Markup: `&nbsp;` in the name of the Netherlands Organisation for Applied Scientific Research (4)
* [AI in Practice: Insights from a Community Survey of Biohackathon Participants](https://index.biohackrxiv.org/2025/10/12/pza7v.html) (pza7v_v1)
  * Notes: 8 (Authors contributed equally) and 9 (Corresponding authors)
* [4th BioHackathon Germany report: Exploring Gamification Strategies to Enhance Bioinformatics Training](https://index.biohackrxiv.org/2026/08/10/dfwm9.html) (dfwm9_v1)
  * Markup: `\-` in the names of two affiliations of the Ruhr University Bochum (3 and 4)

## Affiliation that no author has

The index and the PDF agree, but the numbers in the preprint may be wrong.

1 preprint.

* [BH25DE report: On the path to machine-actionable training materials](https://index.biohackrxiv.org/2026/01/26/un6cd.html) (un6cd_v1)
  * Alban Gaignard has European Molecular Biology Laboratory (8), while the PDF also lists the University of Nantes (9), which no author has

## Differences in the authors

Found while comparing the affiliations; this is not a full check of the authors.

8 preprints.

* [An evaluation of EDAM coverage in the Tools Ecosystem and prototype integration of Galaxy and WorkflowHub systems](https://index.biohackrxiv.org/2023/02/16/79kje.html) (79kje)
  * Only in the PDF: Adrián Rošinec
* [Onboarding suite for Federated EGA nodes](https://index.biohackrxiv.org/2023/04/06/dsz3y.html) (dsz3y)
  * Only in the PDF: Albert Hornos Vidal, Liisa Lado-Villar, Alexandros Dimopoulos, David Salgado, Konstantinos Koumpouras and Martin Norling
* [BioHackJP 2023 Report R3: Expand the pathway analysis environment to non-model organisms](https://index.biohackrxiv.org/2023/07/12/4uskb.html) (4uskb)
  * Naoya Oec in the index, Naoya Oishi in the PDF
* [AI in Practice: Insights from a Community Survey of Biohackathon Participants](https://index.biohackrxiv.org/2025/10/12/pza7v.html) (pza7v_v1)
  * Julie Koblitz in the index, Julia Koblitz in the PDF
  * Pipiporn Noisagul in the index, Pitiporn Noisagul in the PDF
* [Translating and Formalizing the MIRAGE Guidelines to a Prototype MIRAGE Ontology and DCAT3 Extension Vocabulary for Glycomics Data Management](https://index.biohackrxiv.org/2025/09/30/wj8bz.html) (wj8bz_v1)
  * No affiliation was added: Achille Zappa is listed twice in paper.md. The PDF has SOKA University, Glycan and Life Systems Integration Center (GaLSIC)
* [Mining the potential of knowledge graphs for metadata on training](https://index.biohackrxiv.org/2025/11/29/gv2ac.html) (gv2ac_v1)
  * Jerven Bollman in the index, Jerven Bolleman in the PDF
* [2nd SpatialData Hackathon: Frameworks, Formats and Interoperability](https://index.biohackrxiv.org/2026/06/07/s6bph.html) (s6bph_v2)
  * Only in the PDF: Katarzyna Kedziora and Peter Todd
* [Eurobioc2026 BiocContainer Report](https://index.biohackrxiv.org/2026/06/15/acxky.html) (acxky_v1)
  * MichaelB. Stadler in the index, Michael B. Stadler in the PDF
