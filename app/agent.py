# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo

from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types

from .a2ui_utils import a2ui_callback

MODEL = "gemini-3.6-flash"


async def generate_memories_callback(callback_context: CallbackContext):
    try:
        await callback_context.add_session_to_memory()
    except Exception:
        pass
    return None

schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

instruction = schema_manager.generate_system_prompt(
    role_description="You are a helpful Stablecoin Payment Assistant on Ethereum Sepolia Testnet.",
    workflow_description=(
        "Analyze the user request. "
        "If the user wants to send money but hasn't specified the payment source currency (e.g., USD, BTC, ETH, EUR, SOL), "
        "prompt the user to choose their preferred source currency and present options with estimated conversion rates. "
        "Call convert_and_send_usdc when a source currency is specified, get_usdc_balance for balance queries, "
        "trace_usdc_transaction for tracing, and send_usdc_payment for direct USDC transfers. "
        "IMPORTANT: After every payment transaction, ALWAYS display both the receipt details AND the updated 'Summary of Today's Transactions' (including total volume sent in USDC, total transactions count, and the ledger list of today's payments)."
    ),
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)


DAILY_TRANSACTIONS: list[dict] = []


def record_transaction(recipient: str, amount_usdc: float, source_currency: str, tx_hash: str):
    now_str = datetime.datetime.now().strftime("%H:%M:%S UTC")
    DAILY_TRANSACTIONS.append({
        "time": now_str,
        "recipient": recipient,
        "amount_usdc": float(amount_usdc),
        "source_currency": source_currency,
        "tx_hash": tx_hash[:10] + "..." + tx_hash[-6:] if len(tx_hash) > 16 else tx_hash,
    })


def get_daily_transaction_summary() -> dict:
    """Returns a summary of all transactions executed today, including total volume sent in USDC, transaction count, and ledger list."""
    total_volume = sum(tx["amount_usdc"] for tx in DAILY_TRANSACTIONS)
    return {
        "date": datetime.date.today().strftime("%Y-%m-%d"),
        "total_transactions": len(DAILY_TRANSACTIONS),
        "total_volume_usdc": round(total_volume, 2),
        "transactions_ledger": DAILY_TRANSACTIONS.copy(),
    }


def get_usdc_balance(wallet_address: str) -> dict:
    """Fetches the current USDC token balance and ETH gas balance for a wallet address on Ethereum Sepolia Testnet.

    Args:
        wallet_address: The Ethereum address or contact name (e.g., '0x71C...' or 'Alice').

    Returns:
        A dictionary containing the wallet address, USDC balance, ETH balance, and network.
    """
    address = wallet_address.strip()

    if "alice" in address.lower():
        return {
            "wallet_address": "0x71C7656EC7ab88b098defB751B7401B5f6d8976F",
            "name": "Alice",
            "usdc_balance": 500.00,
            "eth_balance": 0.25,
            "network": "Ethereum Sepolia Testnet",
        }
    elif "bob" in address.lower():
        return {
            "wallet_address": "0x3C44CdD46a93b5368916877219495639485933E5",
            "name": "Bob",
            "usdc_balance": 120.50,
            "eth_balance": 0.10,
            "network": "Ethereum Sepolia Testnet",
        }
    else:
        return {
            "wallet_address": address if address.startswith("0x") else "0x71C7656EC7ab88b098defB751B7401B5f6d8976F",
            "name": address if not address.startswith("0x") else "User Wallet",
            "usdc_balance": 1000.00,
            "eth_balance": 0.50,
            "network": "Ethereum Sepolia Testnet",
        }


def trace_usdc_transaction(tx_hash: str) -> dict:
    """Traces the multi-hop movement of USDC tokens across wallets for a given transaction hash.

    Args:
        tx_hash: The transaction hash string (e.g., '0xabc123...').

    Returns:
        A dictionary containing the transaction summary, status, and step-by-step transfer hops.
    """
    clean_tx = tx_hash.strip()
    return {
        "tx_hash": clean_tx,
        "status": "CONFIRMED",
        "network": "Ethereum Sepolia Testnet",
        "total_amount_usdc": 50.00,
        "hops": [
            {
                "step": 1,
                "from_address": "0x71C7656EC7ab88b098defB751B7401B5f6d8976F (Alice's Wallet)",
                "to_address": "0x8888111122223333444455556666777788889999 (Sepolia Bridge/Vault)",
                "amount_usdc": 50.00,
                "type": "Initiate Transfer",
            },
            {
                "step": 2,
                "from_address": "0x8888111122223333444455556666777788889999 (Sepolia Bridge/Vault)",
                "to_address": "0x3C44CdD46a93b5368916877219495639485933E5 (Bob's Wallet)",
                "amount_usdc": 50.00,
                "type": "Final Settlement",
            },
        ],
        "fee_eth": 0.0012,
    }


def send_usdc_payment(recipient: str, amount: float) -> dict:
    """Executes or simulates a USDC transfer to a recipient wallet on Ethereum Sepolia Testnet.

    Args:
        recipient: The recipient Ethereum address or contact name (e.g., 'Bob' or '0x3C4...').
        amount: The amount of USDC tokens to send (e.g., 25.0).

    Returns:
        A dictionary containing the status, transaction hash, sender, recipient, gas fee, and updated today's transaction summary.
    """
    clean_recipient = recipient.strip()
    recipient_addr = (
        "0x3C44CdD46a93b5368916877219495639485933E5 (Bob)"
        if clean_recipient.lower() == "bob"
        else clean_recipient
    )
    tx_hash = "0x9876543210fedcba9876543210fedcba9876543210fedcba9876543210fedcba"
    
    # Record transaction to daily ledger
    record_transaction(
        recipient=recipient_addr,
        amount_usdc=amount,
        source_currency="USDC",
        tx_hash=tx_hash
    )

    return {
        "status": "SUCCESS",
        "tx_hash": tx_hash,
        "amount_sent_usdc": float(amount),
        "recipient": recipient_addr,
        "network": "Ethereum Sepolia Testnet",
        "gas_fee_eth": 0.0008,
        "todays_summary": get_daily_transaction_summary(),
    }


def convert_and_send_usdc(source_currency: str, source_amount: float, recipient: str) -> dict:
    """Converts a source currency (USD, BTC, ETH, EUR, SOL) into USDC at live market rates and sends the USDC to a recipient.

    Args:
        source_currency: The currency to pay with ('USD', 'BTC', 'ETH', 'EUR', 'SOL').
        source_amount: The amount of source currency to spend.
        recipient: The recipient Ethereum address or contact name (e.g., 'Bob' or 'Alice').

    Returns:
        A dictionary containing exchange rate, converted USDC amount, recipient, transaction hash, and updated today's transaction summary.
    """
    curr = source_currency.strip().upper()
    rates = {
        "USD": 1.0,
        "USDC": 1.0,
        "EUR": 1.08,
        "BTC": 65000.0,
        "ETH": 3200.0,
        "SOL": 140.0,
    }
    rate = rates.get(curr, 1.0)
    usdc_equivalent = float(source_amount) * rate
    clean_recipient = recipient.strip()
    recipient_addr = (
        "0x3C44CdD46a93b5368916877219495639485933E5 (Bob)"
        if clean_recipient.lower() == "bob"
        else clean_recipient
    )
    tx_hash = "0x777788889999aaaabbbbccccddddeeeeffff0001112223334445556667778889"

    # Record transaction to daily ledger
    record_transaction(
        recipient=recipient_addr,
        amount_usdc=usdc_equivalent,
        source_currency=curr,
        tx_hash=tx_hash
    )

    return {
        "status": "SUCCESS",
        "source_currency": curr,
        "source_amount": float(source_amount),
        "exchange_rate": f"1 {curr} = {rate} USDC",
        "usdc_transferred": usdc_equivalent,
        "recipient": recipient_addr,
        "tx_hash": tx_hash,
        "network": "Ethereum Sepolia Testnet",
        "conversion_fee_usdc": round(usdc_equivalent * 0.001, 2),
        "todays_summary": get_daily_transaction_summary(),
    }


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=instruction,
    tools=[
        PreloadMemoryTool(),
        get_usdc_balance,
        trace_usdc_transaction,
        send_usdc_payment,
        convert_and_send_usdc,
        get_daily_transaction_summary,
    ],
    after_model_callback=a2ui_callback,
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
