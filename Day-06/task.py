import os
import csv
from typing import Literal
from dotenv import load_dotenv
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent

from langgraph.graph import StateGraph, START, END


# ==========================================
# 1. ENVIRONMENT AND MODEL SETUP
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=api_key,
    temperature=0
)


# ==========================================
# 2. FLOWER SHOP MENU
# ==========================================

FLOWER_MENU = {
    "Rose Bouquet": 499,
    "Lily Bouquet": 699,
    "Tulip Bouquet": 899,
    "Mixed Flower Bouquet": 999,
    "Premium Wedding Bouquet": 1499
}
FLOWER_COLOURS = [
    "Red",
    "Pink",
    "White",
    "Yellow",
    "Purple",
    "Orange"
]


# ==========================================
# 3. FLOWER SHOP TOOLS
# ==========================================

@tool
def get_bouquet_price(bouquet_name: str) -> str:
    """Get the price of a flower bouquet."""

    for name, price in FLOWER_MENU.items():
        if bouquet_name.lower() in name.lower():
            return f"{name} costs ₹{price}."

    return "Bouquet not found. Please check the menu."


@tool
def check_flower_availability(bouquet_name: str) -> str:
    """Check whether a flower bouquet is available."""

    for name in FLOWER_MENU:
        if bouquet_name.lower() in name.lower():
            return f"{name} is available."

    return "Please contact the shop to confirm availability."


@tool
def get_delivery_details() -> str:
    """Get flower shop delivery information."""

    return (
        "Bloom & Blossom offers home delivery and shop pickup. "
        "Please provide your delivery address when ordering."
    )


@tool
def save_flower_order(
    customer_name: str,
    bouquet_name: str,
    quantity: int,
    flower_colour: str
) -> str:
    """Save a customer flower order to a CSV file."""

    matched_name = next(
        (name for name in FLOWER_MENU
         if bouquet_name.lower() in name.lower()),
        None
    )

    if not matched_name:
        return "Invalid bouquet name. Order was not saved."

    if not customer_name.strip():
        return "Customer name cannot be empty."

    if quantity < 1:
        return "Quantity must be at least 1."

    matched_colour = next(
        (colour for colour in FLOWER_COLOURS
         if flower_colour.strip().lower() == colour.lower()),
        None
    )

    if not matched_colour:
        return (
            "Invalid flower colour. Choose from: "
            + ", ".join(FLOWER_COLOURS)
        )

    filename = "bloom_blossom_orders.csv"

    file_exists = (
        os.path.exists(filename)
        and os.path.getsize(filename) > 0
    )

    total = FLOWER_MENU[matched_name] * quantity

    with open(filename, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Customer Name",
                "Bouquet",
                "Quantity",
                "Flower Colour",
                "Total Price"
            ])

        writer.writerow([
            customer_name.strip(),
            matched_name,
            quantity,
            matched_colour,
            total
        ])

    return f"Order saved successfully. Total: ₹{total}"


# ==========================================
# 4. LANGGRAPH STATE AND INTENT CLASSIFIER
# ==========================================

class FlowerShopState(TypedDict):
    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = customer wants to buy flowers or place an order; "
            "faq = asks about prices, availability or delivery; "
            "other = greetings or unrelated messages"
        )
    )


classifier = llm.with_structured_output(Intent)


# ==========================================
# 5. CREATE FAQ AGENT AND ORDER AGENT
# ==========================================

FAQ_PROMPT = """
You are the FAQ assistant for Bloom & Blossom flower shop.

Use get_bouquet_price to check prices.
Use check_flower_availability to check availability.
Use get_delivery_details for delivery questions.

Never guess information.
If you do not know an answer, say you will check with the shop.
Keep answers short and friendly.
"""

ORDER_PROMPT = """
You are the order assistant for Bloom & Blossom flower shop.

Collect the customer's name, bouquet name, quantity and preferred flower colour.
Only accept these flower colours: Red, Pink, White, Yellow, Purple and Orange.
Use get_bouquet_price to calculate the total.
Check availability before proceeding.

Ask the customer to confirm the order before saving it.
Only call save_flower_order after the customer clearly confirms.
Never save an order without confirmation.

Keep answers short and friendly.
"""

faq_agent = create_agent(
    model=llm,
    tools=[
        get_bouquet_price,
        check_flower_availability,
        get_delivery_details
    ],
    system_prompt=FAQ_PROMPT
)

order_agent = create_agent(
    model=llm,
    tools=[
        get_bouquet_price,
        check_flower_availability,
        save_flower_order
    ],
    system_prompt=ORDER_PROMPT
)


# ==========================================
# 6. LANGGRAPH WORKFLOW NODES
# ==========================================

def classify(state: FlowerShopState) -> dict:
    result = classifier.invoke(state["message"])
    return {"intent": result.intent}


def ask_agent(agent, message: str) -> str:
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })

    return result["messages"][-1].content


def answer_faq(state: FlowerShopState) -> dict:
    reply = ask_agent(faq_agent, state["message"])
    return {"reply": reply}


def take_order(state: FlowerShopState) -> dict:
    reply = ask_agent(order_agent, state["message"])
    return {"reply": reply}


def other(state: FlowerShopState) -> dict:
    return {
        "reply": (
            "Welcome to Bloom & Blossom! "
            "I can help with bouquets, prices and flower orders."
        )
    }


def route(state: FlowerShopState) -> str:
    return state["intent"]


# ==========================================
# 7. BUILD LANGGRAPH WORKFLOW
# ==========================================

builder = StateGraph(FlowerShopState)

builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "faq": "faq",
        "order": "order",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

graph = builder.compile()


# ==========================================
# 8. TEST WORKFLOW
# ==========================================

def test_workflow():

    test_messages = [
        "What is the price of the Rose Bouquet?",
        "I want to order 2 Tulip Bouquets.",
        "Hello! How are you?"
    ]

    for message in test_messages:

        print("\nCustomer:", message)

        result = graph.invoke({
            "message": message,
            "intent": "",
            "reply": ""
        })

        print("Detected Intent:", result["intent"])
        print("Agent Reply:", result["reply"])
        print("-" * 50)


# ==========================================
# 9. INTERACTIVE CHAT
# ==========================================

def chat():

    print("\nWelcome to Bloom & Blossom!")
    print("Type 'exit' to stop the conversation.")

    while True:

        message = input("\nCustomer: ").strip()

        if message.lower() == "exit":
            print("Thank you for visiting Bloom & Blossom!")
            break

        if not message:
            continue

        try:
            result = graph.invoke({
                "message": message,
                "intent": "",
                "reply": ""
            })

            print("\nBloom & Blossom:", result["reply"])

        except Exception as e:
            print("Something went wrong:", e)


# ==========================================
# 10. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("Bloom & Blossom Day 6 Agentic Workflow")
    print("LangGraph workflow created successfully!")

    test_workflow()

    chat()
