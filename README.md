# Data and code: physical, social and governance dimensions in research on urban forests and green systems for urban resilience (2015–2025)

This repository contains the coding tables and Python scripts for the dimension analysis in the manuscript "From Urban Forests and Green Systems to Urban Resilience: A Bibliometric Assessment of How Physical, Social and Governance Dimensions Connect (2015–2025)".

## Data

| File | Content |
|---|---|
| wos_accession_numbers.csv | Web of Science accession numbers (UT), publication year and DOI of the 879 analysed publications |
| Table_S1_keyword_coding.xlsx | Coding of the 237 keywords occurring at least five times: frequency, code of each coder, final dimension and ambiguity flag (Table S1) |
| Abstract_coding_Coder1_round_1.xlsx, Abstract_coding_Coder2_round_1.xlsx | Abstract coding of the random sample of 60 publications, first round |
| Abstract_coding_Coder1_round_2.xlsx, Abstract_coding_Coder2_round_2.xlsx | Second round, after the governance rule was clarified |
| Abstract_discussion_completed.xlsx | Decisions on the 22 remaining disagreements |
| Abstract_coding_Final.xlsx | Agreed abstract coding (Table S4) |

Titles and abstracts have been removed from the abstract coding files. Full Web of Science records are not included because the Clarivate licence does not allow redistribution. To rebuild the corpus, search the Web of Science Core Collection for the accession numbers (field tag UT) and export the records as plain text ("Full Record and Cited References").

## Scripts

Run in this order:

1. parse.py – reads the Web of Science plain-text exports and merges keyword synonyms (parse_DE.py: author keywords only).
2. analysis.py – dimensions per publication, chi-square test, observed/expected co-occurrence ratios with permutation tests (1,000 permutations, seed 42), participation coefficients and sensitivity analyses (Section 3.7; Tables S2 and S3).
3. logit.py – logistic regression of single-dimension coverage on stage and number of classified keywords (Table 5).
4. tech_terms.py – method and technology terms coded as physical (Table S3).
5. count_uf.py, make_tree_subset.py – identification of tree-related publications and the subset analysis (Table S3; Fig. S1).
6. compare_abstracts.py, make_final.py – agreement between coders and between abstract and keyword coding (Table S4).
7. figs.py – Figures 8–10. Fig. S1 was drawn with the same script using the tree-related subset.

## Licence

Code: MIT. Data: CC BY 4.0.