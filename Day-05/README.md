\# Day 05 – Memory and RAG: Bloom \& Blossom Flower Shop AI Agent



\## Project Overview



This project is an AI-powered Flower Shop Assistant built using LangChain, Groq, ChromaDB, and LangGraph.



The Bloom \& Blossom AI Agent helps customers explore flower bouquets, check prices, get delivery information, and place flower orders.



Day 05 introduces two important AI agent concepts:



\- \*\*Memory:\*\* Allows the agent to remember customer details during a conversation.

\- \*\*RAG (Retrieval-Augmented Generation):\*\* Allows the agent to retrieve relevant information from a knowledge base before answering questions.



\## Flower Shop Menu



| Bouquet | Price |

|---|---:|

| Rose Bouquet | ₹499 |

| Lily Bouquet | ₹699 |

| Tulip Bouquet | ₹899 |

| Mixed Flower Bouquet | ₹999 |

| Premium Wedding Bouquet | ₹1,499 |



\## Technologies Used



\- Python

\- LangChain

\- LangChain Groq

\- Groq LLM (`openai/gpt-oss-20b`)

\- ChromaDB

\- LangGraph

\- Pydantic

\- CSV for order storage

\- Python-dotenv



\## Main Features



\### 1. Flower Bouquet Price Checking



The agent checks the menu and provides accurate bouquet prices using the `get\_bouquet\_price()` tool.



\### 2. Flower Availability



The `check\_flower\_availability()` tool checks whether a requested bouquet is listed in the menu.



\### 3. Delivery Information



The `get\_delivery\_details()` tool provides information about home delivery and shop pickup.



\### 4. RAG – Retrieval-Augmented Generation



RAG helps the agent retrieve relevant information from its flower shop knowledge base.



\- Flower shop FAQs are stored in ChromaDB.

\- Customer questions are converted into embeddings by ChromaDB.

\- Relevant information is retrieved using similarity search.

\- The retrieved information helps the AI generate an appropriate answer.



The `search\_flower\_faq()` tool performs knowledge retrieval.



\### 5. Conversation Memory



Conversation memory is implemented using LangGraph's `InMemorySaver`.



The agent uses a `thread\_id` to identify each conversation.



This allows the agent to remember customer information within the same conversation while keeping separate conversations independent.



\### 6. Structured Order Validation



Pydantic is used through the `FlowerOrder` model to validate customer order details.



The required information includes:



\- Customer name

\- Bouquet name

\- Quantity

\- Flower colour

\- Delivery date

\- Delivery address

\- Optional greeting card message



\### 7. Order Saving



The `save\_flower\_order()` tool saves confirmed orders into `bloom\_blossom\_orders.csv`.



It also calculates the total order amount based on bouquet price and quantity.



The agent asks for customer confirmation before saving an order.



\## Tools Created



| Tool | Purpose |

|---|---|

| `get\_bouquet\_price()` | Checks bouquet prices |

| `check\_flower\_availability()` | Checks bouquet availability |

| `get\_delivery\_details()` | Provides delivery information |

| `search\_flower\_faq()` | Retrieves information from ChromaDB |

| `save\_flower\_order()` | Validates and saves customer orders |



\## Project Structure



```text

Day-05/

│

├── Day-05.ipynb

├── task.py

├── README.md

├── The\_Little\_Lantern.pdf

└── bloom\_blossom\_orders.csv

```



\## Installation



Install the required Python libraries:



```bash

pip install langchain langchain-groq langgraph chromadb pydantic python-dotenv

```



\## API Configuration



Create a `.env` file in the project folder:



```text

GROQ\_API\_KEY=your\_groq\_api\_key

```



\*\*Note:\*\* Never upload the `.env` file or expose your API key on GitHub. Use `.env.example` as a template instead.



\## Sample Test Results



The following tests were performed successfully:



1\. RAG Test – The agent answered a question about home delivery.

2\. Price Test – The agent returned the Rose Bouquet price as ₹499.

3\. Memory Test – The agent remembered the customer's name, Priya.

4\. Separate Conversation Test – A different thread did not remember Priya's name.

5\. Order Calculation – Two Rose Bouquets were calculated as ₹998.

6\. Order Confirmation – The agent requested confirmation before saving.

7\. CSV Order Saving – The confirmed order was saved successfully.



\### Sample Customer Order



| Field | Value |

|---|---|

| Customer Name | Priya |

| Bouquet | Rose Bouquet |

| Quantity | 2 |

| Colour | Red |

| Delivery Date | 2026-12-05 |

| Delivery Address | Ravulapalem, Andhra Pradesh |

| Total Amount | ₹998 |

| Order Status | Saved |



\## Learning Outcomes



Through this project, I learned:



\- What Retrieval-Augmented Generation (RAG) is.

\- How embeddings and vector databases support information retrieval.

\- How to create and use a ChromaDB knowledge base.

\- How to implement conversation memory using LangGraph.

\- How `thread\_id` maintains separate conversations.

\- How to combine memory, RAG, tools, and an LLM in one AI agent.

\- How to validate and save customer orders using Pydantic and CSV.



\## Conclusion



The Bloom \& Blossom Flower Shop AI Agent demonstrates how an AI agent can use tools, memory, and RAG to provide a more helpful customer experience.



This project helped me understand how an agent can retrieve information, remember conversations, answer customer questions, and complete order-related tasks.

