<div align="center">

# Removal of Hallucination on Hallucination: Debate-Augmented RAG

<h4>
  <a href='https://github.com/Huenao' target='_blank'>Wentao Hu<sup>1</sup></a>
  ·
  <a href='https://wengyuzhang.com/' target='_blank'>Wengyu Zhang<sup>1</sup></a>
  ·
  <a href='https://yyjiang.com/' target='_blank'>Yiyang Jiang<sup>1</sup></a>
  ·
  <a href='https://www.zhangchen.info/' target='_blank'>Chen Jason Zhang<sup>1</sup></a>
  ·
  <a href='https://www4.comp.polyu.edu.hk/~x1wei/' target='_blank'>Xiaoyong Wei<sup>2,1,*</sup></a>
  ·
  <a href='https://www4.comp.polyu.edu.hk/~csqli/' target='_blank'>Qing Li<sup>1</sup></a>
</h4>

<p><sup>1</sup>The Hong Kong Polytechnic University &nbsp;&nbsp;<sup>2</sup>Sichuan University
<br><sup>*</sup>Corresponding author &nbsp;&nbsp;


[![arXiv](http://img.shields.io/badge/arXiv-2505.18581-B31B1B.svg)](https://arxiv.org/abs/2505.18581)
[![Conference](https://img.shields.io/badge/ACL_2025-grey.svg?style=flat&logo=data:image/svg+xml;base64,PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0iVVRGLTgiIHN0YW5kYWxvbmU9Im5vIj8+CjwhLS0gQ3JlYXRlZCB3aXRoIElua3NjYXBlIChodHRwOi8vd3d3Lmlua3NjYXBlLm9yZy8pIC0tPgo8c3ZnCiAgIHhtbG5zOnN2Zz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciCiAgIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIKICAgdmVyc2lvbj0iMS4wIgogICB3aWR0aD0iNjgiCiAgIGhlaWdodD0iNjgiCiAgIGlkPSJzdmcyIj4KICA8ZGVmcwogICAgIGlkPSJkZWZzNCIgLz4KICA8cGF0aAogICAgIGQ9Ik0gNDEuOTc3NTUzLC0yLjg0MjE3MDllLTAxNCBDIDQxLjk3NzU1MywxLjc2MTc4IDQxLjk3NzU1MywxLjQ0MjExIDQxLjk3NzU1MywzLjAxNTggTCA3LjQ4NjkwNTQsMy4wMTU4IEwgMCwzLjAxNTggTCAwLDEwLjUwMDc5IEwgMCwzOC40Nzg2NyBMIDAsNDYgTCA3LjQ4NjkwNTQsNDYgTCA0OS41MDA4MDIsNDYgTCA1Ni45ODc3MDgsNDYgTCA2OCw0NiBMIDY4LDMwLjk5MzY4IEwgNTYuOTg3NzA4LDMwLjk5MzY4IEwgNTYuOTg3NzA4LDEwLjUwMDc5IEwgNTYuOTg3NzA4LDMuMDE1OCBDIDU2Ljk4NzcwOCwxLjQ0MjExIDU2Ljk4NzcwOCwxLjc2MTc4IDU2Ljk4NzcwOCwtMi44NDIxNzA5ZS0wMTQgTCA0MS45Nzc1NTMsLTIuODQyMTcwOWUtMDE0IHogTSAxNS4wMTAxNTUsMTcuOTg1NzggTCA0MS45Nzc1NTMsMTcuOTg1NzggTCA0MS45Nzc1NTMsMzAuOTkzNjggTCAxNS4wMTAxNTUsMzAuOTkzNjggTCAxNS4wMTAxNTUsMTcuOTg1NzggeiAiCiAgICAgc3R5bGU9ImZpbGw6I2VkMWMyNDtmaWxsLW9wYWNpdHk6MTtmaWxsLXJ1bGU6ZXZlbm9kZDtzdHJva2U6bm9uZTtzdHJva2Utd2lkdGg6MTIuODk1NDExNDk7c3Ryb2tlLWxpbmVjYXA6YnV0dDtzdHJva2UtbGluZWpvaW46bWl0ZXI7c3Ryb2tlLW1pdGVybGltaXQ6NDtzdHJva2UtZGFzaGFycmF5Om5vbmU7c3Ryb2tlLWRhc2hvZmZzZXQ6MDtzdHJva2Utb3BhY2l0eToxIgogICAgIHRyYW5zZm9ybT0idHJhbnNsYXRlKDAsIDExKSIKICAgICBpZD0icmVjdDIxNzgiIC8+Cjwvc3ZnPgo=)](https://aclanthology.org/2025.acl-long.770/)


</div>

## Research branches

- `feat/adaptive-drag`: the previously published adaptive answering / early-stop work.
- `codex/retrieval-optimization`: subsequent retrieval experiments (A-D, Relation-D,
  NoGate and NoRelation), with the original three-round, nine-call answering stage.

The retrieval branch starts from the saved adaptive branch to reuse common runtime
and evaluation utilities; its retrieval experiments do not enable answer early
stopping. See [retrieval experiments and branch workflow](RETRIEVAL_OPTIMIZATION.md)
for protocols, results, CPU checks, and independent development.

## Adaptive DRAG Extension

This repository is an unofficial research extension of the official
[Debate-Augmented RAG](https://github.com/Huenao/Debate-Augmented-RAG)
implementation for the ACL 2025 paper
[Removal of Hallucination on Hallucination: Debate-Augmented RAG](https://aclanthology.org/2025.acl-long.770/).

The extension adds:

- adaptive routing for retrieval debate;
- evidence extraction before answer generation;
- response-debate judging and early stopping;
- LLM and retriever call counting;
- DeepSeek API configuration and a small local E5 index workflow.

Original source attribution is retained. New modifications in this repository
are maintained by [James-wu-max](https://github.com/James-wu-max). The project
remains distributed under the Apache License 2.0 included in `LICENSE`.


## 🌟 Introduction
*The upstream repository is the official implementation of **DRAG**
(**D**ebate-Augmented **RAG**), a novel training-free framework designed to
reduce hallucinations in Retrieval-Augmented Generation (RAG) systems. This
repository builds Adaptive DRAG on top of that implementation.*

![DRAG](./assets/drag_framework.png)

Retrieval-Augmented Generation (RAG) is designed to mitigate hallucinations in large language models (LLMs) by retrieving relevant external knowledge to support factual generation. However, *biased or erroneous retrieval results can mislead the generation, compounding the hallucination problem rather than solving it*. In this work, we refer to this cascading issue as *__Hallucination on Hallucination__*, a phenomenon where the model's factual mistakes are not just due to internal reasoning flaws, but also triggered or worsened by unreliable retrieved content.

To address this, we implement **DRAG**, a training-free framework that integrates multi-agent debate (MAD) mechanisms into both the retrieval and generation stages. These debates help dynamically refine queries, reduce bias, and promote factually grounded, robust answers.

## 🔥 News

🔥 __[May 24, 2025]:__ The paper and Code were released!\
🔥 __[May 16, 2025]:__ Our paper was accepted by **ACL 2025**!


## 🚀 QuickStart
### Installation
Clone this repository, then create a `drag` conda environment and install the packages.
```bash
# clone repository
git clone https://github.com/Huenao/Debate-Augmented-RAG.git
# create conda env
conda create -n drag
conda activate drag
# install packages
pip install -r requirements.txt
```

> 💡 **Note:** If you encounter any issues when installing the Python packages using the commands above, we recommend following the official installation instructions provided by [FlashRAG#Installation](https://github.com/RUC-NLPIR/FlashRAG/tree/main#wrench-installation) instead.


### Dataset
The datasets used in this project follow the same format as those pre-processed by [FlashRAG#Datasets](https://github.com/RUC-NLPIR/FlashRAG/tree/main#datasets). All datasets are available at [Huggingface datasets](https://huggingface.co/datasets/RUC-NLPIR/FlashRAG_datasets).

After downloading the dataset, please create a `/dataset` folder in the project directory and place the downloaded data inside. The directory structure should be as follows:
```bash
Debate-Augmented-RAG
├── assets
├── config
├── dataset
│   ├── 2wiki
│   ├── HotpotQA
│   ├── NQ
│   ├── PopQA
│   ├── StrategyQA
│   └── TriviaQA
├── misc
├── model
├── output
├── wiki_corpus
├── main.py
├── README.md
└── requirements.txt
```
Currently, DRAG supports only the following six datasets: `NQ`, `TriviaQA`, `PopQA`, `2WikiMultihopQA`, `HotpotQA`, and `StrategyQA`.
>💡 **Note:** If you wish to use a custom dataset path, simply modify the `data_dir` field in `config/base_config.yaml` accordingly.

### Document Corpus & Index
We use the `wiki18_100w` dataset provided by [FlashRAG#index](https://github.com/RUC-NLPIR/FlashRAG/tree/main?tab=readme-ov-file#index) as the document corpus, along with the preprocessed index generated by its `e5-base-v2` retriever.

Both the document corpus and the index can be downloaded from the `retrieval_corpus` folder at [ModelScope](https://www.modelscope.cn/datasets/hhjinjiajie/FlashRAG_Dataset/files).

After downloading, please create a `wiki_corpus` folder in the project root and place both files inside it. The directory structure should look like:

```bash
Debate-Augmented-RAG
├── assets
├── config
├── dataset
├── misc
├── model
├── output
├── wiki_corpus
│   ├── e5_flat_inner.index
│   └── wiki18_100w.jsonl
├── main.py
├── README.md
└── requirements.txt
```
>💡 **Note:** If you wish to use a custom corpus path, simply modify the `index_path` and `corpus_path` field in `config/base_config.yaml` accordingly.

### Base Model
This project supports all LLMs compatible with HuggingFace and vLLM. Please specify the path to your downloaded model using the `model2path` field in `config/base_config.yaml`.


### Running
```bash
python main.py --method_name "DRAG" \
               --gpu_id "0" \
               --dataset_name "StrategyQA" \
               --generator_model "llama3-8B-instruct"
```
* `--method_name`: Specifies the RAG method to use, supports: `DRAG`, `Adaptive DRAG`, `Naive Gen`, `Naive RAG`, `FLARE`, `Iter-RetGen`, `IRCoT`, `SuRe`, `Self-RAG`, `MAD`.
* `--gpu_id`: Specifies the GPU device ID to use.
* `--dataset_name`: Specifies the dataset to use, supports the following options: `NQ`, `TriviaQA`, `PopQA`, `2wiki`, `HotpotQA`, `StrategyQA`
* `--generator_model`: Specifies the generation model to use.

Additionally, when using DRAG, you can customize the number of debate rounds for each phase by setting the `--max_query_debate_rounds` and `--max_answer_debate_rounds` parameters, which control the Retrieval Debate and Response Debate stages, respectively.

To run Adaptive DRAG with DeepSeek and the included local E5 configuration,
set `DEEPSEEK_API_KEY` in `.env`, then run:

```bash
python main.py --method_name "Adaptive DRAG" \
               --config_path "config/configs/DeepSeek-Small-E5.json" \
               --dataset_name "StrategyQA" \
               --test_sample_num 100
```

### Visualization

To better visualize and analyze the results, we use [HTML4Vision](https://github.com/mtli/HTML4Vision) to generate HTML files that visualize the entire debate process.
```bash
python misc/vis_naive_gen.py --file_path output/path-to-results-folder
```

## ✨ Acknowledgments
[FlashRAG](https://github.com/RUC-NLPIR/FlashRAG/tree/main): A Python toolkit for the reproduction and development of Retrieval Augmented Generation (RAG) research. We thank the authors for their excellent work.


## 🔗 Citation
Thank you for your interest in our work. If this work is useful to you, please cite it as follows:
```bibtex
@inproceedings{hu-etal-2025-removal,
    title = "Removal of Hallucination on Hallucination: Debate-Augmented {RAG}",
    author = "Hu, Wentao  and
      Zhang, Wengyu  and
      Jiang, Yiyang  and
      Zhang, Chen Jason  and
      Wei, Xiaoyong  and
      Qing, Li",
    booktitle = "Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)",
    month = jul,
    year = "2025",
    address = "Vienna, Austria",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2025.acl-long.770/",
    pages = "15839--15853",
    ISBN = "979-8-89176-251-0",
}
```
