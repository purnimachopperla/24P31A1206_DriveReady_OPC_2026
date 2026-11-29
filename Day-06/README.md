\# Day 06 – Workflows, Planning and LangGraph



\## Project: Bloom \& Blossom Flower Shop



\### 1. Introduction

Bloom \& Blossom is a flower shop assistant built using Agentic AI concepts. It helps customers check bouquet prices, check flower availability, get delivery information and place flower orders.



\### 2. Objective

The objective of this project is to understand workflows, intent classification, multiple agents and conditional routing using LangGraph.



\### 3. Technologies Used

\- Python

\- LangChain

\- LangGraph

\- Groq LLM

\- Pydantic

\- CSV



\### 4. Flower Menu



| Bouquet | Price |

|---|---:|

| Rose Bouquet | ₹499 |

| Lily Bouquet | ₹699 |

| Tulip Bouquet | ₹899 |

| Mixed Flower Bouquet | ₹999 |

| Premium Wedding Bouquet | ₹1,499 |



\### 5. Tools Created

\- `get\_bouquet\_price()` – Checks bouquet prices.

\- `check\_flower\_availability()` – Checks bouquet availability.

\- `get\_delivery\_details()` – Provides delivery information.

\- `save\_flower\_order()` – Saves customer orders in a CSV file.



\### 6. Agents

\*\*FAQ Agent:\*\* Answers questions about prices, availability and delivery.



\*\*Order Agent:\*\* Collects customer details, checks bouquet prices and availability, and saves confirmed orders.



\### 7. LangGraph Workflow

The workflow classifies customer messages into three categories:



1\. \*\*FAQ\*\* – Customer questions.

2\. \*\*Order\*\* – Customers who want to place an order.

3\. \*\*Other\*\* – Greetings and unrelated messages.



The classifier routes each message to the appropriate node. Each node returns a response and the workflow ends.



\### 8. Project Files

\- `task.py` – Python implementation.

\- `Day-06.ipynb` – Google Colab notebook.

\- `bloom\_blossom\_orders.csv` – Saved flower orders.

\- `bloom\_blossom\_graph.png` – Workflow visualization.

\- `.env.example` – Environment variable example.

\- `README.md` – Project documentation.



\### 9. How to Run



Install the required packages:



```bash

pip install langchain langchain-groq langgraph python-dotenv pydantic typing\_extensions

```



Create a `.env` file containing:



```env

GROQ\_API\_KEY=your\_groq\_api\_key

```



Run the program:



```bash

python task.py

```



\### 10. Conclusion

Through this project, I learned how to build a multi-agent workflow using LangGraph, classify customer intents, route messages using conditional edges, create specialized agents and save flower orders using Python and CSV.

