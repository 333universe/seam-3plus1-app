# seam-3plus1-app

**Interactive Multi-Agent AI Control Plane & Google Colab Playground** powered by [`seam-3plus1`](https://github.com).

[![Open In Colab](https://google.com)](https://google.com)

## What It Does

- **Streamlit Visual Control Plane (`app.py`):** Route live prompts or context chunks across **Executor (`E`)**, **Verifier (`B`)**, and **Explorer (`C`)** models (offline simulator or any Ollama / OpenAI-compatible API), inject hollow `H2` echo-chamber cavities, and watch the conserved `E / B / C / O` weights and Betti numbers react in real time.
- **Google Colab Notebook (`notebooks/seam_3plus1_interactive_demo.ipynb`):** Zero-setup interactive walkthrough installing `seam-3plus1` from GitHub and plotting simplex shock & recovery trajectories.

## Quickstart

```bash
git clone https://github.com
cd seam-3plus1-app
pip install -e .
streamlit run app.py
