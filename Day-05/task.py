
"""
Bloom & Blossom Flower Shop AI Agent
Day 05 - Memory and RAG
"""

import os
import csv
from typing import Literal

import chromadb
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver


# ==========================================
# 1. ENVIRONMENT AND LLM SETUP
# ==========================================

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("Please set GROQ_API_KEY in your .env file.")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

print("Bloom & Blossom AI model connected!")


# ==========================================
# 2. FLOWER SHOP MENU
# ==========================================

MENU = {
    "Rose Bouquet": 499,
    "Lily Bouquet": 699,
    "Tulip Bouquet": 899,
    "Mixed Flower Bouquet": 999,
    "Premium Wedding Bouquet": 1499
}

ORDERS_FILE = "bloom_blossom_orders.csv"


# ==========================================
# 3. PYDANTIC ORDER MODEL
# ==========================================

class FlowerOrder(BaseModel):
    name: str
    bouquet: Literal[
        "Rose Bouquet",
        "Lily Bouquet",
        "Tulip Bouquet",
        "Mixed Flower Bouquet",
        "Premium Wedding Bouquet"
    ]
    quantity: int = Field(ge=1)
    flower_colour: str
    delivery_date: str
    delivery_address: str
    message: str = "No message"


# ==========================================
# 4. RAG KNOWLEDGE BASE
# ==========================================

FAQS = [
    "Bloom & Blossom offers home delivery. Customers must provide their complete delivery address.",
    "Customers can also choose to collect their flower bouquets from the shop.",
    "Rose Bouquet costs Rs. 499.",
    "Lily Bouquet costs Rs. 699.",
    "Tulip Bouquet costs Rs. 899.",
    "Mixed Flower Bouquet costs Rs. 999.",
    "Premium Wedding Bouquet costs Rs. 1499.",
    "Customers should provide their name, bouquet, quantity, flower colour, delivery date and delivery address to place an order.",
    "Customers can request an optional greeting card message with their flower order."
]

# Create ChromaDB collection
chroma_client = chromadb.Client()

faq_collection = chroma_client.get_or_create_collection(
    name="bloom_blossom_faq"
)

# Add knowledge documents
faq_collection.upsert(
    ids=[f"faq_{i}" for i in range(len(FAQS))],
    documents=FAQS
)

print("Bloom & Blossom knowledge base ready!")


# ==========================================
# 5. FLOWER SHOP TOOLS
# ==========================================

@tool
def get_bouquet_price(bouquet: str) -> str:
    """Get the price of a flower bouquet."""

    # Accept common short names
    bouquet_name = bouquet.strip().lower()

    for item in MENU:
        if bouquet_name == item.lower():
            return f"{item} costs Rs. {MENU[item]}."

        if bouquet_name == item.lower().replace(" bouquet", ""):
            return f"{item} costs Rs. {MENU[item]}."

    return (
        "Bouquet not found. Available bouquets: "
        + ", ".join(MENU.keys())
    )


@tool
def check_flower_availability(bouquet: str) -> str:
    """Check whether a bouquet is listed in the flower shop menu."""

    for item in MENU:
        if bouquet.strip().lower() in [
            item.lower(),
            item.lower().replace(" bouquet", "")
        ]:
            return f"{item} is available in our menu."

    return "This bouquet is not listed in our current menu."


@tool
def get_delivery_details() -> str:
    """Get the available flower shop delivery options."""

    return (
        "Home delivery and shop pickup are available. "
        "Please provide the complete delivery address for home delivery."
    )


@tool
def search_flower_faq(question: str) -> str:
    """Search the flower shop knowledge base for relevant information."""

    results = faq_collection.query(
        query_texts=[question],
        n_results=3
    )

    documents = results.get("documents", [[]])[0]

    if not documents:
        return "I could not find this information. Please check with the shop owner."

    return "\n".join(documents)


@tool
def save_flower_order(
    name: str,
    bouquet: str,
    quantity: int,
    flower_colour: str,
    delivery_date: str,
    delivery_address: str,
    message: str = "No message"
) -> str:
    """Validate and save a confirmed flower order to a CSV file."""

    try:
        order = FlowerOrder(
            name=name,
            bouquet=bouquet,
            quantity=quantity,
            flower_colour=flower_colour,
            delivery_date=delivery_date,
            delivery_address=delivery_address,
            message=message
        )

        total = MENU[order.bouquet] * order.quantity

        file_exists = (
            os.path.exists(ORDERS_FILE)
            and os.path.getsize(ORDERS_FILE) > 0
        )

        with open(
            ORDERS_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            if not file_exists:
                writer.writerow([
                    "Name",
                    "Bouquet",
                    "Quantity",
                    "Colour",
                    "Delivery Date",
                    "Address",
                    "Message",
                    "Total"
                ])

            writer.writerow([
                order.name,
                order.bouquet,
                order.quantity,
                order.flower_colour,
                order.delivery_date,
                order.delivery_address,
                order.message,
                total
            ])

        return (
            f"Order saved successfully! "
            f"Total amount: Rs. {total}"
        )

    except Exception as e:
        return f"Could not save the order: {str(e)}"


print("Flower shop tools created successfully!")


# ==========================================
# 6. AGENT INSTRUCTIONS
# ==========================================

SYSTEM_PROMPT = """
You are Bloom & Blossom, a friendly and helpful flower shop AI assistant.

Your responsibilities:

1. Help customers choose flower bouquets.
2. Use get_bouquet_price to check bouquet prices.
3. Use check_flower_availability to check the menu.
4. Use get_delivery_details for delivery options.
5. Use search_flower_faq to retrieve shop information.
6. Never invent prices, policies or delivery details.

ORDER PROCESS:

Collect these details:
- Customer name
- Bouquet
- Quantity
- Flower colour
- Delivery date
- Delivery address
- Optional greeting card message

Calculate the total using the actual menu price.

IMPORTANT ORDER RULES:

- Summarize the complete order before saving.
- Ask the customer for clear confirmation.
- Save the order only after the customer confirms.
- Never save an order without confirmation.
- After saving, tell the customer that the order was saved.

CONVERSATION MEMORY:

- Remember customer details within the same conversation.
- If the customer provides information already given, do not ask again.
- Different thread IDs represent separate customer conversations.

AFTER ORDER SAVING:

- If the customer says "no", "no thanks", or
  "nothing else", understand that they do not need further help.
- Do not offer cancellation or modification unless the customer
  explicitly asks to cancel or change the saved order.
- A saved order must not be treated as cancelled just because
  the customer says "no" to needing anything else.

Be polite, concise and helpful.
"""


# ==========================================
# 7. CREATE AGENT WITH MEMORY
# ==========================================

memory = InMemorySaver()

agent = create_agent(
    model=llm,
    tools=[
        get_bouquet_price,
        check_flower_availability,
        get_delivery_details,
        search_flower_faq,
        save_flower_order
    ],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory
)

print("Bloom & Blossom Day 5 AI Agent created successfully!")


# ==========================================
# 8. CHAT FUNCTION WITH THREAD MEMORY
# ==========================================

def chat(thread_id: str, user_input: str) -> str:

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    response = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": user_input}
            ]
        },
        config=config
    )

    return response["messages"][-1].content


# ==========================================
# 9. TEST RAG AND CONVERSATION MEMORY
# ==========================================

if __name__ == "__main__":

    print("\nWelcome to Bloom & Blossom Flower Shop!")

    # RAG test
    print("\nRAG Test:")
    print(chat(
        "test_customer_1",
        "Do you offer home delivery?"
    ))

    # Price test
    print("\nPrice Test:")
    print(chat(
        "test_customer_2",
        "What is the price of Rose Bouquet?"
    ))

    # Memory test
    print("\nMemory Test:")
    print(chat(
        "customer_1",
        "My name is Priya."
    ))

    print(chat(
        "customer_1",
        "What is my name?"
    ))

    # Separate conversation test
    print("\nSeparate Conversation Test:")
    print(chat(
        "customer_2",
        "What is my name?"
    ))

    # Interactive chat
    print("\nStart chatting with Bloom & Blossom!")
    print("Type 'exit' to stop the agent.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("Thank you for visiting Bloom & Blossom!")
            break

        if not user_input:
            continue

        response = chat("main_customer", user_input)

        print("\nBloom & Blossom:", response)
        print()
