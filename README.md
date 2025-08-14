# OpenReviewScrapper
### Objective
AI-model to output paper reviews reliably for conferences

### Scrapper
1. open review api
2. llm part
3. data anlaysis
4. visual rep

FILES:
1. general scrapper - api se scores, accept/reject, ID
2. Folder prompts - version tracker, current prompts
3. gemini reviewer: given id and number of prompts, outputs result
4. ##### AI reviewers Folder - prompts [folder] , gemini reviewer script, 
5. <prompt/trial number>_<conf>_rev.json and <conference>_rev.jsonl
6. #### Data INPUT Folder: json files (all inputs)[folder] , jsonl files for sorted and unsorted combined output [folder] , general scraper and sorter
7. #### Data Ouptut Folder: various json outputs and combined jsonl, 
8. #### Analysis Folder: stat analysis script, visual script, visual storage folder
9. data analysis script: takes output and input jsonl, studies stuffs
10. ALSO make a requirements.txt we agree on, and study toml venv env etc
