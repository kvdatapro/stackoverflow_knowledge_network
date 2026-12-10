# StackOverflow Knowledge Network

**COSC 329 | Learning Analytics | Final Project**

## 1. Project Overview

This project investigates knowledge exchange within the StackOverflow Python community using social network analysis and Bloom's Taxonomy. Questions are classified into cognitive levels, and interactions between answerers and askers are represented as a directed, weighted network.

The objective is to identify structurally prominent knowledge providers and recipients, examine the cognitive categories associated with their interactions, and visualize patterns of knowledge exchange.

- [GitHub repository](https://github.com/kvdatapro/stackoverflow_knowledge_network)
- [Project presentation video](https://youtu.be/9k4LlUi2T6A?si=-iCaAuFgYgQeuapc)

## 2. Project Status

All five pipeline stages executed successfully in the final offline verification (added the log). All 9 existing automated tests passed.
The project supports live API collection, offline reproduction, cognitive classification, network construction, centrality analysis and static visualization.

Known limitations are documented in Section 10. No machine learning training is required.

## 3. Repository Structure

```text
stackoverflow_knowledge_network/
├── data/
│   ├── raw/
│   │   ├── questions.csv
│   │   ├── answers.csv
│   │   ├── users.csv
│   │   └── collection_metadata.json
│   └── processed/
│       ├── questions_classified.csv
│       ├── interactions.csv
│       └── network_metrics.csv
├── src/
│   ├── data_collection.py
│   ├── blooms_classifier.py
│   ├── network_builder.py
│   ├── network_analysis.py
│   └── visualization.py
├── tests/
│   ├── mock_data.py
│   ├── test_pipeline.py
│   └── test_data/
│       ├── mock_questions.csv
│       ├── mock_answers.csv
│       └── mock_users.csv
├── visualizations/
│   ├── overall_network.png
│   └── blooms_taxonomy_networks.png
├── report/
├── main.py
├── requirements.txt
├── verification.log
├── .gitignore
└── README.md
```

| File or directory | Responsibility |
| --- | --- |
| `main.py` | Coordinates the five pipeline stages and command line options. |
| `src/data_collection.py` | Retrieves API data or loads existing CSV files. |
| `src/blooms_classifier.py` | Classifies questions and records classification reasons. |
| `src/network_builder.py` | Cleans interactions, constructs the graph and selects active users. |
| `src/network_analysis.py` | Calculates and exports degree centrality and HITS scores. |
| `src/visualization.py` | Generates the overall network and six cognitive subnetworks. |
| `data/raw/` | Saved input dataset and collection metadata. |
| `data/processed/` | Classified questions, valid interactions and network metrics. |
| `tests/` | Automated tests and mock datasets. |
| `visualizations/` | Generated PNG figures. |
| `report/` | Intended location of the final project report. |
| `verification.log` | Recorded test and pipeline execution output. |

## 4. Installation and Reproduction

### Requirements

The final verification used Python 3.14.10. The dependency versions recorded for the project environment are:

| Package | Version |
| --- | --- |
| requests | 2.34.2 |
| pandas | 3.1.0 |
| networkx | 3.7 |
| matplotlib | 3.11.2 |
| numpy | 2.5.4 |
| scipy | 1.18.1 |

### Setup

Clone the repository and run the following commands from its root directory:

```bash
git clone https://github.com/kvdatapro/stackoverflow_knowledge_network.git
cd stackoverflow_knowledge_network
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```


### Recommended execution: Offline mode

```bash
python3 main.py --offline --tag python --target-nodes 20
```

Offline mode loads the saved raw CSV files without making API requests. It is the recommended method for reproducing the results in this README and the final report. Generated processed files and visualizations are overwritten on execution. HITS rankings among tied users may vary.

### Optional execution: Live mode

```bash
python3 main.py --tag python --target-nodes 20
```

Live mode requires internet access and retrieves current StackOverflow data. Successful live collection overwrites the raw dataset and metadata, so results may differ from those reported here. Preserve the submitted dataset before running live collection.

| Argument | Default | Description |
| --- | --- | --- |
| `--tag` | `python` | Topic tag for live API collection. |
| `--offline` | Disabled | Load existing raw CSV files. |
| `--target-nodes` | `20` | Maximum number of selected users for the filtered graph. |

Changing the tag in offline mode does not change the saved dataset.

## 5. Dataset and Provenance

Data was obtained from the Stack Exchange REST API v2.3 (`https://api.stackexchange.com/2.3`). The collection module requests up to 30 questions sorted by recent activity and up to three pages of associated answers, with 100 answers per page. Requests use a 15 second timeout. If live extraction fails, the module can fall back to existing local CSV files.

| Attribute | Final dataset |
| --- | --- |
| Selected tag | Python |
| Collection timestamp (UTC) | 2026-12-10T20:38:59.542318+00:00 |
| Questions | 30 |
| Answers | 101 |
| Identified users | 115 |
| Valid answer interactions | 92 |
| Source | Actual API data, as recorded in collection metadata |

The raw dataset contains question titles, bodies, identifiers, tags, scores, view counts and timestamps; answer identifiers, associated question identifiers, owner information, scores, acceptance status and timestamps; and user identifiers, display names, reputation and account types. Answer bodies are not retained in the exported answer dataset.

The sample is activity based rather than random and is not representative of the entire StackOverflow community.

## 6. Methodology

### Stage 1: Data Collection

The collection module retrieves questions and associated answers and consolidates identified users by user ID. Raw records are exported to three CSV files. Successful live collection also generates `collection_metadata.json`.

### Stage 2: Bloom's Taxonomy Classification

The classifier assigns each question to one of six cognitive levels using a predefined dictionary of cognitive action verbs and computing terminology.

| Level | Example keywords |
| --- | --- |
| Remembering | recall, define, identify |
| Understanding | explain, describe, concept |
| Applying | implement, execute, calculate |
| Analyzing | debug, diagnose, bottleneck |
| Evaluating | critique, justify, recommend |
| Creating | architect, design, invent |

Question titles and bodies are combined. Preprocessing decodes HTML entities, removes code blocks, HTML tags, URLs and most punctuation, and converts text to lowercase. Single words are matched by token presence, while phrases and hyphenated keywords are matched by substring.

When multiple categories match, the priority order is Creating, Evaluating, Analyzing, Applying, Understanding and Remembering. Questions without matching keywords default to Applying. The classifier records a classification reason for every question.

This is a deterministic rule based method, not a trained machine learning model. Repeating the title does not provide effective frequency weighting because the classifier uses keyword presence.

### Stage 3: Network Construction and Filtering

Questions and answers are joined using `question_id`. Records with missing user IDs, self answers and duplicate answer IDs are excluded. The inner join also excludes answers without a matching collected question.

A directed NetworkX graph represents users participating in valid interactions. Edges point from answerer to asker. Repeated interactions between the same directed user pair are aggregated into a weighted edge. Each edge also stores counts by the Bloom category of the associated questions.

User activity is calculated as:

`Total activity = Questions posted + Answers provided`

Users are ranked by total activity, then answer count, then question count, in descending order. The top 20 graph users are selected to form an induced subgraph containing only edges between selected users. Activity counts are derived from the collected post records, not exclusively from valid graph interactions.

### Stage 4: Network Analysis

Four metrics are calculated on the filtered graph:

| Metric | Interpretation |
| --- | --- |
| In degree centrality | Fraction of other users from whom a user receives answers. |
| Out degree centrality | Fraction of other users to whom a user provides answers. |
| HITS hub score | Structural importance of answerers connected to prominent recipients. |
| HITS authority score | Structural importance of recipients connected to prominent answerers. |

Degree centrality divides the number of distinct incoming or outgoing connections by the number of other users in the graph. HITS (Hyperlink Induced Topic Search) computes mutually reinforcing hub and authority scores using the graph adjacency matrix, with normalized scores and a maximum of 500 iterations.

NetworkX HITS uses edge weights when present. The current filtered graph has only unit weight edges, making weighted and unweighted adjacency equivalent for these results. The existing console label describing HITS as unweighted is therefore imprecise in general.

Scores are rounded to four decimal places and exported to `network_metrics.csv`.

### Stage 5: Visualization

The overall graph displays user names, directed edges, node sizes based on total activity and edge widths based on answer counts. A spring layout with seed 42 supports reproducible positioning. Node and edge sizes are bounded for readability.

The Bloom visualization contains six panels with shared node positions. Each panel retains all selected users but displays only edges associated with its cognitive category. Active nodes are coloured and inactive nodes are grey. Both figures are exported at 300 DPI.

## 7. Final Results

The following results correspond to the saved December 10, 2026 dataset and the verified offline execution with 20 target nodes.

### 7.1 Question Classification

| Cognitive level | Questions | Percentage |
| --- | ---: | ---: |
| Remembering | 1 | 3.3% |
| Understanding | 1 | 3.3% |
| Applying | 24 | 80.0% |
| Analyzing | 1 | 3.3% |
| Evaluating | 1 | 3.3% |
| Creating | 2 | 6.7% |
| **Total** | **30** | **100%** |

Individual percentages are rounded. Applying dominates the classification distribution, which is consistent with practical programming discussions, but the default assignment rule may contribute to this result.

### 7.2 Network Statistics

| Metric | Full graph | Filtered graph |
| --- | ---: | ---: |
| Nodes | 108 | 20 |
| Unique directed pairs | 91 | 5 |
| Answer interactions | 92 | 5 |
| Directed network density | 0.79% | 1.32% |
| Isolated nodes | 0 | 12 |

The full graph contains only users participating in valid interactions. Nine of the 101 collected answers were not retained; the exact breakdown by exclusion reason has not been established. The difference between 92 interactions and 91 directed pairs reflects one additional interaction between an existing directed pair.

The filtered graph retains 5.43% of valid answer interactions, and 60% of selected users are isolated. This demonstrates that high activity does not guarantee connectivity among selected users.

### 7.3 Centrality and HITS

| Metric | Reported highest scoring user | Score |
| --- | --- | ---: |
| In degree centrality | SalientGreen | 0.1579 |
| Out degree centrality | ShadowRanger | 0.0526 |
| HITS hub | Christian Jensen | 0.3333 |
| HITS authority | SalientGreen | 1.0000 |

SalientGreen receives answers from three distinct users in the filtered network, giving an in degree centrality of 3/19. The maximum out degree is one distinct recipient, giving a centrality of 1/19. The reported top hub and out degree users should not be interpreted as unique winners because scores may be tied. HITS authority of 1.0000 reflects normalized structural concentration, not perfect answer quality or expertise.

### 7.4 Overall Network

![Overall StackOverflow knowledge network](visualizations/overall_network.png)

The visualization illustrates the sparsity of the activity selected network and the distinction between posting activity and structural connectivity.

### 7.5 Cognitive Subnetworks

![Bloom's Taxonomy interaction subnetworks](visualizations/blooms_taxonomy_networks.png)

| Cognitive level | Directed pairs | Answer interactions |
| --- | ---: | ---: |
| Remembering | 0 | 0 |
| Understanding | 0 | 0 |
| Applying | 4 | 4 |
| Analyzing | 0 | 0 |
| Evaluating | 0 | 0 |
| Creating | 1 | 1 |
| **Total** | **5** | **5** |

Applying accounts for 80% of retained answer interactions and Creating accounts for 20%. These counts describe interactions within the filtered graph, not the distribution of all collected questions. Cognitive labels are inherited from questions rather than independently assigned to answers.

## 8. Automated Testing and Verification

Run the existing tests from the repository root:

```bash
python3 -m unittest tests.test_pipeline -v
```

The test suite uses controlled mock data to check expected behavior independently of the live API.

| ID | Test | Acceptance criterion | Result |
| --- | --- | --- | --- |
| T01 | Bloom classification | Six predefined examples match their expected cognitive levels. | PASS |
| T02 | Edge direction | Answerer to asker edge exists and the unintended reverse edge does not. | PASS |
| T03 | Edge aggregation | Repeated answers accumulate into the expected edge weight and Bloom attributes. | PASS |
| T04 | Degree centrality | Calculated values match expected graph topology. | PASS |
| T05 | Empty inputs | Tested interaction, graph and metric functions handle empty inputs. | PASS |
| T06 | Missing user IDs | Tested records with missing user identifiers are excluded. | PASS |
| T07 | Duplicate records | Duplicate answer IDs are removed. | PASS |
| T08 | Unanswered questions | Questions without answers do not create interactions. | PASS |
| T09 | Activity filtering | Tested graph selection returns the requested subset size and includes the expected active user. | PASS |

**Final test result:** 9 tests passed in 0.098 seconds using Python 3.14.10.

The full offline pipeline was also executed successfully through all five stages. This provides integration evidence in addition to the unit tests. The tests do not independently establish classification accuracy, HITS correctness, live API reliability or visual quality.

To regenerate the verification log on a shell supporting `tee`:

```bash
python3 -m unittest tests.test_pipeline -v 2>&1 | tee verification.log
python3 main.py --offline --tag python --target-nodes 20 2>&1 | tee -a verification.log
```

See [verification.log](verification.log) for the recorded execution evidence.

## 9. Deliverables and Assessment Mapping

| Assessment component | Points | Supporting materials |
| --- | ---: | --- |
| Documentation | 5 | README, project status, repository structure, methodology and limitations. |
| Feature completeness | 30 | Five implemented pipeline stages, source modules, generated outputs and presentation video. |
| Working and tested | 10 | Automated test suite, mock datasets, acceptance criteria and verification log. |
| Code link and testability | 5 | GitHub repository, dependency requirements and offline reproduction instructions. |
| Final report | 10 | Final report in `report/` when included, with methodology, results and testing evidence. |
| Discussion | 10 | Interpretation, methodological limitations and potential improvements in this README and the final report. |
| **Total** | **70** | |

This table maps available evidence to assessment categories; it does not represent awarded grades.

## 10. Limitations and Potential Improvements

- **Sampling:** A small activity based sample from one tag cannot support broad conclusions about the entire community. Larger samples and multiple tags could improve coverage.
- **Cognitive classification:** Keyword matching cannot reliably interpret context, negation or grammatical variation. Default Applying assignments and priority rules may introduce bias. Independent human annotation or semantic classification could improve validity.
- **Network filtering:** Selecting users by activity can remove most interactions and create isolated nodes. Alternative selection strategies or sensitivity analysis across different target sizes could improve understanding of the network.
- **Metric interpretation:** Degree and HITS scores describe connectivity, not answer correctness, expertise or learning outcomes. Votes, accepted answer status and reputation are not incorporated into the current metrics.
- **HITS error handling:** Calculation exceptions produce zero scores without an explicit warning. Only one highest scoring user is printed per metric, even when ties exist.
- **API reliability:** Explicit API backoff handling is not implemented. Live extraction can fail or return changing data; offline mode supports reproduction using the saved records.
- **Visualization:** Static PNGs do not support interactive exploration. Cognitive panels inherit question labels and do not independently evaluate answer content.
- **Validation:** The existing tests cover selected behaviors but do not establish general classification accuracy or exhaustive pipeline reliability.

These improvements are possible future work, not implemented features.

## 11. Generated Outputs

| Output | Scope |
| --- | --- |
| [Classified questions](data/processed/questions_classified.csv) | All 30 questions with cognitive labels and reasons. |
| [Interactions](data/processed/interactions.csv) | All 92 valid answer interactions before graph filtering. |
| [Network metrics](data/processed/network_metrics.csv) | Centrality and HITS scores for the 20 selected users. |
| [Overall network](visualizations/overall_network.png) | Filtered user interaction graph. |
| [Bloom subnetworks](visualizations/blooms_taxonomy_networks.png) | Six cognitive interaction panels. |
| [Collection metadata](data/raw/collection_metadata.json) | Dataset provenance. |
| [Verification log](verification.log) | Automated testing and offline execution evidence. |

## 12. References and Resources

- Stack Exchange API documentation: https://api.stackexchange.com/docs
- NetworkX documentation: https://networkx.org/documentation/stable/
- Matplotlib documentation: https://matplotlib.org/stable/
- Pandas documentation: https://pandas.pydata.org/docs/
- Anderson, L. W., and Krathwohl, D. R. (Eds.). (2001). *A Taxonomy for Learning, Teaching, and Assessing: A Revision of Bloom's Taxonomy of Educational Objectives*. Longman.
- Kleinberg, J. M. (1999). Authoritative sources in a hyperlinked environment. *Journal of the ACM*, 46(5), 604–632. https://doi.org/10.1145/324133.324140
- AI Usage - formatting documents (README), code writing help (CHATGPT, CLAUDE)