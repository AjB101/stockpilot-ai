"""
StockPilot AI
Agentic inventory management assistant.

The agent can:
- Check inventory
- Identify low-stock products
- Calculate reorder amounts
- Update inventory with human approval
- Log every tool call
"""

import os
import json
import sqlite3
import logging

from dotenv import load_dotenv
from openai import OpenAI


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

DATABASE_NAME = "inventory.db"

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def log_tool_call(tool_name, arguments, result):
    """Log every tool call for traceability and auditing."""

    logging.info(
        "TOOL=%s | ARGS=%s | RESULT=%s",
        tool_name,
        arguments,
        result
    )


# --------------------------------------------------
# TOOL 1: CHECK INVENTORY
# --------------------------------------------------

def check_inventory(product_name: str) -> dict:
    """Look up the current inventory information for a product."""

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT product_name, category, current_stock,
               minimum_stock, target_stock
        FROM inventory
        WHERE LOWER(product_name) = LOWER(?)
        """,
        (product_name,)
    )

    row = cursor.fetchone()
    connection.close()

    if row:
        result = {
            "product_name": row[0],
            "category": row[1],
            "current_stock": row[2],
            "minimum_stock": row[3],
            "target_stock": row[4],
            "is_low_stock": row[2] < row[3]
        }
    else:
        result = {
            "error": f"Product '{product_name}' was not found."
        }

    log_tool_call(
        "check_inventory",
        {"product_name": product_name},
        result
    )

    return result



# --------------------------------------------------
# TOOL 2: CALCULATE REORDER
# --------------------------------------------------

def calculate_reorder(product_name: str) -> dict:
    """Calculate how many units should be ordered to reach target stock."""

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT product_name, current_stock, target_stock
        FROM inventory
        WHERE LOWER(product_name) = LOWER(?)
        """,
        (product_name,)
    )

    row = cursor.fetchone()
    connection.close()

    if row:
        reorder_amount = max(row[2] - row[1], 0)

        result = {
            "product_name": row[0],
            "current_stock": row[1],
            "target_stock": row[2],
            "recommended_reorder": reorder_amount
        }
    else:
        result = {
            "error": f"Product '{product_name}' was not found."
        }

    log_tool_call(
        "calculate_reorder",
        {"product_name": product_name},
        result
    )

    return result



# --------------------------------------------------
# TOOL 3: UPDATE INVENTORY
# HIGH-RISK ACTION - HUMAN APPROVAL REQUIRED
# --------------------------------------------------

def update_inventory(product_name: str, new_stock: int) -> dict:
    """
    Update inventory stock.

    This changes persistent business data, so explicit
    human approval is required before execution.
    """

    print("\n⚠️ HUMAN APPROVAL REQUIRED")
    print("--------------------------------")
    print(f"Product: {product_name}")
    print(f"Proposed new stock level: {new_stock}")
    print("This action will modify the inventory database.")

    approval = input("Approve this change? (yes/no): ").strip().lower()

    if approval != "yes":
        result = {
            "status": "cancelled",
            "message": "Inventory update was not approved."
        }

        log_tool_call(
            "update_inventory",
            {
                "product_name": product_name,
                "new_stock": new_stock
            },
            result
        )

        return result

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE inventory
        SET current_stock = ?
        WHERE LOWER(product_name) = LOWER(?)
        """,
        (new_stock, product_name)
    )

    connection.commit()

    rows_changed = cursor.rowcount

    connection.close()

    if rows_changed == 0:
        result = {
            "error": f"Product '{product_name}' was not found."
        }
    else:
        result = {
            "status": "success",
            "product_name": product_name,
            "new_stock": new_stock
        }

    log_tool_call(
        "update_inventory",
        {
            "product_name": product_name,
            "new_stock": new_stock
        },
        result
    )

    return result




# --------------------------------------------------
# TOOL DEFINITIONS FOR DEEPSEEK
# --------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": (
                "Check the current inventory level, minimum stock, "
                "target stock, and low-stock status for a product."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The exact product name."
                    }
                },
                "required": ["product_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_reorder",
            "description": (
                "Calculate the recommended number of units to reorder "
                "for a product based on its current and target stock."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The exact product name."
                    }
                },
                "required": ["product_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_inventory",
            "description": (
                "Update a product's inventory level. This modifies "
                "persistent business data and requires human approval."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The exact product name."
                    },
                    "new_stock": {
                        "type": "integer",
                        "description": "The new inventory quantity."
                    }
                },
                "required": ["product_name", "new_stock"]
            }
        }
    }
]




# --------------------------------------------------
# TOOL EXECUTOR
# --------------------------------------------------

def execute_tool(tool_name: str, arguments: dict):
    """Route the agent's requested tool call to the correct Python function."""

    if tool_name == "check_inventory":
        return check_inventory(**arguments)

    if tool_name == "calculate_reorder":
        return calculate_reorder(**arguments)

    if tool_name == "update_inventory":
        return update_inventory(**arguments)

    return {
        "error": f"Unknown tool: {tool_name}"
    }


# --------------------------------------------------
# AGENT LOOP
# --------------------------------------------------

SYSTEM_PROMPT = """
You are StockPilot AI, an inventory management assistant
for a fictional electronics retailer.

Your job is to help store managers understand and manage
inventory using the available tools.

Rules:
1. Use tools whenever inventory data is required.
2. Never invent inventory numbers.
3. Use calculate_reorder when the user asks how many units
   should be reordered.
4. Use update_inventory only when the user explicitly asks
   to change an inventory quantity.
5. Inventory updates require human approval inside the tool.
6. Explain results clearly and concisely.
"""


def run_agent(user_message: str) -> str:
    """Run the manual DeepSeek agent loop."""

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    while True:

        response = client.chat.completions.create(
            model="deepseek-v4-flash",
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.2
        )

        assistant_message = response.choices[0].message

        messages.append(assistant_message)

        # If DeepSeek does not request a tool,
        # we have reached the final answer.
        if not assistant_message.tool_calls:
            return assistant_message.content

        # Execute every tool requested by the agent.
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\n Agent selected tool: {tool_name}")
            print(f" Arguments: {arguments}")

            result = execute_tool(
                tool_name,
                arguments
            )

            print(f" Tool result: {result}")

            # Give the tool result back to DeepSeek.
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                }
            )




# --------------------------------------------------
# COMMAND-LINE INTERFACE
# --------------------------------------------------

def main():

    print("=" * 55)
    print("📦 StockPilot AI")
    print("Agentic Inventory Management Assistant")
    print("=" * 55)

    print("\nAsk me about inventory, reorder recommendations,")
    print("or inventory updates.")

    print("\nType 'exit' to quit.")

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("\nStockPilot AI: Goodbye!")
            break

        if not user_input:
            continue

        try:
            response = run_agent(user_input)

            print(f"\nStockPilot AI: {response}")

        except Exception as error:
            print(f"\n❌ Error: {error}")


if __name__ == "__main__":
    main()