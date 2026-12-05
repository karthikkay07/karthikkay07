<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Hi, I'm Karthik, AI / ML Engineer. Making LLMs faster, smarter and cheaper to run, from GPU to production.">
</p>

<p align="center">
  <a href="https://github.com/karthikkay07">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&duration=2600&pause=900&color=A78BFA&center=true&vCenter=true&width=720&lines=Quantising+LLMs+so+they+fit+where+they+shouldn't;Routing+every+query+to+the+right+model;Squeezing+tokens%2Fsec+out+of+every+GPU;Evaluating+models+before+users+do" alt="Typing animation: Quantising LLMs, routing queries, squeezing tokens per second out of GPUs, evaluating models">
  </a>
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/karthik-k17879"><img src="https://img.shields.io/badge/LinkedIn-karthik--k17879-0b1020?style=for-the-badge&logo=linkedin&logoColor=0A66C2" alt="LinkedIn"></a>
  <a href="mailto:karthik17879@gmail.com"><img src="https://img.shields.io/badge/Email-karthik17879%40gmail.com-0b1020?style=for-the-badge&logo=gmail&logoColor=f472b6" alt="Email"></a>
  <a href="https://github.com/karthikkay07?tab=repositories"><img src="https://img.shields.io/badge/Repos-explore-0b1020?style=for-the-badge&logo=github&logoColor=22d3ee" alt="Repositories"></a>
  <img src="https://komarev.com/ghpvc/?username=karthikkay07&style=for-the-badge&color=7c3aed&label=PROFILE+VIEWS" alt="Profile views">
</p>

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
  <img src="assets/terminal.svg" width="760" alt="Terminal: whoami. Karthik, AI/ML engineer focused on LLM inference, quantisation, GPU-aware optimisation, semantic routing and evals.">
</p>

<details>
<summary><b>🧠&nbsp; Open my model card</b></summary>
<br>

```python
from dataclasses import dataclass, field

@dataclass
class Karthik:
    role: str = "AI / ML Engineer"
    architecture: str = "curiosity + benchmarks + too many GPU dashboards"
    trained_on: list = field(default_factory=lambda: [
        "LLM inference & serving", "quantisation (GGUF, Q4/Q8)",
        "intent classification & routing", "evaluation pipelines",
    ])
    languages: tuple = ("Python", "Go", "TypeScript")
    objective: str = "minimise latency · maximise usefulness"
    known_failure_mode: str = "will benchmark the benchmark"

    def collaborate(self, idea: str) -> str:
        return f"Let's build {idea!r} 🚀"
```

</details>

<details>
<summary><b>🔬&nbsp; How I approach an ML problem</b></summary>
<br>

```mermaid
flowchart LR
    A([Problem]) --> B[Baseline<br/>and metrics]
    B --> C[Profile<br/>CPU · GPU · memory]
    C --> D{Bottleneck?}
    D -- compute --> E[Quantise · batch<br/>offload layers]
    D -- quality --> F[Better data · prompts<br/>routing · evals]
    E --> G[Re-measure]
    F --> G
    G -->|not there yet| C
    G -->|ship it| H([Production])
```

</details>

<img src="assets/divider.svg" width="100%" alt="">

<h2 align="center">⚡ Featured work</h2>
<p align="center"><sub>Click a card to open the repo · expand <b>Under the hood</b> to see how it works</sub></p>

<p align="center">
  <a href="https://github.com/karthikkay07/semantic-router"><img src="assets/card-semantic-router.svg" width="49%" alt="Semantic Router (Go): LLM-based intent classification that routes queries to specialised models"></a>
  <a href="https://github.com/karthikkay07/gpu-aware-optimiser"><img src="assets/card-gpu-aware-optimiser.svg" width="49%" alt="GPU-Aware Optimiser (Python): llama.cpp and Streamlit lab for LLM latency and throughput"></a>
</p>
<p align="center">
  <a href="https://github.com/karthikkay07/EvalAI"><img src="assets/card-evalai.svg" width="49%" alt="EvalAI (Python): workspace for evaluating LLM systems"></a>
  <a href="https://github.com/karthikkay07/pixel-buddies"><img src="assets/card-pixel-buddies.svg" width="49%" alt="Pixel Buddies (TypeScript): animated pixel-art companions for Claude Code"></a>
</p>

<details>
<summary><b>⇄&nbsp; Under the hood: Semantic Router</b></summary>
<br>

Instead of keyword matching, an LLM classifier reads the *intent* of each query (with chain-of-thought and session context) and sends it to the model best suited for it, falling back when confidence is low.

```mermaid
flowchart LR
    U([User query]) --> G[Guardrails]
    G --> A[Auth]
    A --> R[Rate limit]
    R --> C{{LLM intent<br/>classifier}}
    S[(Session<br/>context)] -.-> C
    C -- "orders · 0.94" --> M1[Orders model]
    C -- "billing · 0.91" --> M2[Billing model]
    C -- "low confidence" --> FB[Fallback model]
    M1 & M2 & FB --> AN[(Analytics)]
```

</details>

<details>
<summary><b>⚡&nbsp; Under the hood: GPU-Aware Optimiser</b></summary>
<br>

A performance lab on top of `llama.cpp` that shows *why* one configuration beats another: it sweeps hardware and runtime knobs and reports what each one costs.

| Knob | What it changes | What I measure |
|:--|:--|:--|
| CPU vs GPU offload | where layers run | latency, TTFT |
| Threads & batch size | parallelism | tokens/sec, decode speed |
| Quantisation (Q4_K_M ↔ Q8_0) | memory vs quality | RAM / VRAM, system pressure |
| Auto-optimiser | picks the config | routing decision + explanation |

</details>

<img src="assets/divider.svg" width="100%" alt="">

<h2 align="center">🛠️ Toolbox</h2>

<table align="center">
  <tr>
    <td align="center"><b>Languages</b></td>
    <td><img src="https://skillicons.dev/icons?i=python,go,ts,cpp,bash&theme=dark" alt="Python, Go, TypeScript, C++, Bash"></td>
  </tr>
  <tr>
    <td align="center"><b>ML / AI</b></td>
    <td>
      <img src="https://skillicons.dev/icons?i=pytorch,tensorflow,sklearn&theme=dark" alt="PyTorch, TensorFlow, scikit-learn"><br>
      <img src="https://img.shields.io/badge/Hugging_Face-0b1020?style=flat-square&logo=huggingface&logoColor=FFD21E" alt="Hugging Face">
      <img src="https://img.shields.io/badge/llama.cpp-0b1020?style=flat-square&logo=meta&logoColor=0467DF" alt="llama.cpp">
      <img src="https://img.shields.io/badge/CUDA-0b1020?style=flat-square&logo=nvidia&logoColor=76B900" alt="CUDA">
      <img src="https://img.shields.io/badge/Streamlit-0b1020?style=flat-square&logo=streamlit&logoColor=FF4B4B" alt="Streamlit">
      <img src="https://img.shields.io/badge/LangChain-0b1020?style=flat-square&logo=langchain&logoColor=1C3C3C" alt="LangChain">
    </td>
  </tr>
  <tr>
    <td align="center"><b>Infra & Ops</b></td>
    <td><img src="https://skillicons.dev/icons?i=docker,kubernetes,linux,fastapi,redis,postgres,githubactions,aws,git&theme=dark" alt="Docker, Kubernetes, Linux, FastAPI, Redis, Postgres, GitHub Actions, AWS, Git"></td>
  </tr>
</table>

<img src="assets/divider.svg" width="100%" alt="">

<h2 align="center">📈 Training curve</h2>
<p align="center"><sub>Self-hosted stats, re-rendered every day by a GitHub Action in <a href="scripts/profile_stats.py">scripts/profile_stats.py</a></sub></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/karthikkay07/karthikkay07/output/training-curve.svg" width="100%" alt="Training curve: contributions per week over the last year, with totals for contributions, commits, active days, streak and stars">
</p>
<p align="center">
  <img src="https://raw.githubusercontent.com/karthikkay07/karthikkay07/output/languages.svg" width="100%" alt="Share of code by language across public repositories">
</p>

<details open>
<summary><b>🐍&nbsp; Contribution graph, eaten by a snake</b></summary>
<br>
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/karthikkay07/karthikkay07/output/snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/karthikkay07/karthikkay07/output/snake-light.svg">
    <img src="https://raw.githubusercontent.com/karthikkay07/karthikkay07/output/snake-dark.svg" alt="A snake moving across Karthik's GitHub contribution graph" width="100%">
  </picture>
</p>
</details>

<br>

<p align="center">
  <a href="mailto:karthik17879@gmail.com"><img src="assets/footer.svg" width="100%" alt="loss down, throughput up, thanks for stopping by. Click to email Karthik."></a>
</p>
