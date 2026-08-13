# 📦 StockPilot AI

StockPilot AI is an agentic inventory management assistant built with Python, DeepSeek, and SQLite.

The project demonstrates how an AI agent can understand natural-language inventory requests, select appropriate tools, query persistent business data, calculate reorder recommendations, and safely handle database-changing actions through a human-in-the-loop approval checkpoint.

## Business Problem

Small retail businesses need to monitor inventory levels, identify low-stock products, and determine how much inventory should be reordered.

StockPilot AI allows a store manager to interact with inventory data using natural language instead of manually querying a database.

Example requests include:

* "How many Wireless Keyboards do we currently have?"
* "How many USB-C Hubs should we reorder?"
* "Change the Webcam inventory to 20 units."

All inventory data used in this project is fictional and synthetic.

## Key Features

* Natural-language inventory management
* DeepSeek-powered agent
* Manual agent/tool-calling loop
* SQLite persistent data source
* Three business tools
* Automatic low-stock detection
* Reorder quantity calculations
* Tool-call logging and audit trail
* Human-in-the-loop approval for inventory updates
* Environment-variable protection for API credentials

## Agent Tools

### 1. `check_inventory`

Queries the SQLite database for a product and returns:

* Current stock
* Minimum stock
* Target stock
* Product category
* Low-stock status

### 2. `calculate_reorder`

Calculates how many units should be ordered to bring a product from its current inventory level to its target stock level.

Formula:

`recommended reorder = max(target stock - current stock, 0)`

### 3. `update_inventory`

Updates a product's inventory quantity in the SQLite database.

Because this modifies persistent business data, StockPilot treats the operation as a higher-risk action and requires explicit human approval before the database update executes.

## Human-in-the-Loop Safety

Reading inventory data and calculating recommendations are low-risk operations.

Updating inventory is different because an incorrect update could affect business decisions and future inventory records.

StockPilot therefore implements a human approval checkpoint:

```text
AI requests inventory update
          |
          v
Human approval required
       /      \
     YES       NO
      |         |
      v         v
   Update     Cancel
   database   action
```

The approval mechanism is enforced inside the Python tool rather than relying only on the language model to remember to request permission.

## Agent Architecture

```text
User
 |
 v
DeepSeek Agent
 |
 v
Select Appropriate Tool
 |
 +--------------------+
 |         |          |
 v         v          v
Check   Calculate   Update
Stock   Reorder     Inventory
 |         |          |
 v         |          v
SQLite     |      Human Approval
Database   |        Checkpoint
 |         |          |
 +---------+----------+
           |
           v
      Tool Result
           |
           v
     DeepSeek Agent
           |
           v
     Final Response
```

## Agent Loop

StockPilot uses a manual agent loop.

The process is:

1. The user sends a natural-language request.
2. DeepSeek determines whether a tool is needed.
3. The selected Python tool executes.
4. The tool result is returned to DeepSeek as an observation.
5. DeepSeek evaluates the result.
6. The agent either calls another tool or returns a final answer.

This design makes the agent's reasoning/action cycle explicit rather than hiding the process behind an agent framework.

## Logging

Every business tool call is logged to `agent.log`.

The log records:

* Tool name
* Tool arguments
* Tool result
* Timestamp

This provides traceability and an audit trail for agent actions.

Example:

```text
TOOL=check_inventory
ARGS={'product_name': 'Wireless Keyboard'}
RESULT={'current_stock': 8, ...}
```

## Project Structure

```text
stockpilot_ai/
│
├── agent.py
├── setup_database.py
├── requirements.txt
├── README.md
├── .gitignore
├── inventory.db       # generated locally
├── agent.log          # generated at runtime
└── .env               # created locally, not committed
```

> `.env` and the virtual environment are excluded from GitHub to protect credentials and avoid unnecessary files.

## Setup Instructions

### 1. Clone the repository

```bash
git clone <repository-url>
cd stockpilot_ai
```

### 2. Create a virtual environment

Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure the environment variable

Create a `.env` file in the project root:

```text
DEEPSEEK_API_KEY=your_deepseek_api_key
```

Do not commit the `.env` file to source control.

### 5. Create the synthetic inventory database

```powershell
python setup_database.py
```

This creates `inventory.db` and inserts fictional sample inventory records.

### 6. Run StockPilot AI

```powershell
python agent.py
```

## Example Usage

### Inventory Lookup

```text
You: How many Wireless Keyboards do we currently have?

Agent selected tool: check_inventory

StockPilot AI:
We currently have 8 Wireless Keyboards in stock.
The product is currently below its minimum stock level.
```

### Reorder Recommendation

```text
You: How many USB-C Hubs should we reorder?

Agent selected tool: calculate_reorder

StockPilot AI:
You should reorder 26 USB-C Hubs to reach the target stock level.
```

### Protected Inventory Update

```text
You: Change the Webcam inventory to 20 units.

Agent selected tool: update_inventory

HUMAN APPROVAL REQUIRED
Product: Webcam
Proposed new stock level: 20

Approve this change? (yes/no):
```

If approval is denied, the update is cancelled.

If approval is granted, the SQLite database is updated.

## Technologies

* Python
* DeepSeek API
* SQLite
* OpenAI-compatible Python SDK
* python-dotenv
* Python logging

## Security and Responsible AI

StockPilot demonstrates several responsible agent design principles:

* Uses only synthetic business data
* Keeps API credentials outside source code
* Does not allow the LLM to invent inventory values
* Requires tools for inventory retrieval
* Logs business tool activity for traceability
* Requires human approval before modifying persistent inventory records

## Future Improvements

Potential future enhancements include:

* Streamlit dashboard
* Automatic low-stock reports
* Supplier database integration
* Purchase-order generation
* Role-based authorization
* Additional approval controls
* Inventory analytics and visualizations

## Conclusion

StockPilot AI demonstrates how an AI agent can combine natural-language reasoning with deterministic business tools and persistent data while keeping humans involved in higher-risk decisions.

The project emphasizes not only what an AI agent can automate, but also where human oversight should remain part of the workflow.
