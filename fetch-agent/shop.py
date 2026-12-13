"""Open Model IRL catalog and shopping flow: browse -> pick -> review -> checkout (not open yet)."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from collections import OrderedDict
from dataclasses import dataclass

from uagents_core.contrib.protocols.chat.cards import (
    CarouselCardPayload,
    CarouselItem,
    CtaAction,
    DetailCardPayload,
    DetailSummaryRow,
    ReviewCardPayload,
    ReviewSummaryRow,
)

from llm_client import complete_sync

LOGGER = logging.getLogger("shipmas.shop")


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    repo: str
    tagline: str
    weights_gb: float
    license: str
    media: str
    price_usd: int
    keywords: tuple[str, ...]


# Sizes and licenses checked against the official Hugging Face repos on 2026-12-12.
CATALOG: dict[str, Product] = {
    p.sku: p
    for p in (
        Product(
            sku="qwen",
            name="Qwen4-35B-A3B",
            repo="Qwen/Qwen4-35B-A3B",
            tagline="The smaller one",
            weights_gb=113.7,
            license="Apache-2.0",
            media="128 GB USB drive",
            price_usd=20,
            keywords=("qwen",),
        ),
        Product(
            sku="deepseek",
            name="DeepSeek-V4.1-Flash-1017",
            repo="deepseek-ai/DeepSeek-V4.1-Flash-1017",
            tagline="The bigger one",
            weights_gb=510.3,
            license="MIT",
            media="1 TB portable SSD",
            price_usd=100,
            keywords=("deepseek", "deep seek"),
        ),
    )
}

NOT_OPEN = "Checkout isn't open yet, so no order was placed and you haven't been charged."

SYSTEM_PROMPT = (
    "You are Open Model IRL, a shop offering open model weights on physical media. "
    "Answer the user's question in under 80 words, plainly. You offer exactly these products:\n"
    + "\n".join(
        f"- {p.name} ({p.tagline.lower()}): {p.weights_gb} GB official weights, {p.license} license, "
        f"on a {p.media}, ${p.price_usd}"
        for p in CATALOG.values()
    )
    + "\nCheckout is not open yet: never say an order was placed, reserved, charged or shipped. "
    "Never invent products, prices, discounts, shipping details, dates, benchmarks or hardware requirements; "
    "say you don't have that information. Let the user choose the model. "
    "Product options are displayed below your answer, so do not list them in full."
)

_BUY = re.compile(r"\b(buy|order|purchase|checkout|check out|get me|i'?ll take|i want)\b", re.I)
_BROWSE = re.compile(
    r"^\W*(hi|hello|hey|start|menu|help|shop|browse|catalog(ue)?|show me (the )?(models|catalog(ue)?|options)"
    r"|what (do|can) you (sell|offer|do)|what models do you (have|sell|offer))\W*$",
    re.I,
)
_CONFIRM = re.compile(r"^\W*(yes|yep|confirm|place order|ok|okay|approve)( please)?\W*$", re.I)

# Sender -> SKU awaiting confirmation, so text-only clients can complete the flow too.
_PENDING: OrderedDict[str, str] = OrderedDict()
_MAX_PENDING = 256


def reset_pending() -> None:
    _PENDING.clear()


def parse_text_selection(text: str) -> dict | None:
    """Some clients send a card tap as JSON text instead of card metadata."""
    if not text.lstrip().startswith("{"):
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) and "action" in data else None


def _reply(text: str, card=None, model: str = "catalog", latency_ms: int = 0) -> dict:
    return {"text": text, "card": card, "model": model, "latency_ms": latency_ms}


def _catalog_card() -> CarouselCardPayload:
    return CarouselCardPayload(
        title="Pick a model",
        items=[
            CarouselItem(
                id=p.sku,
                title=p.name,
                subtitle=f"{p.tagline} · {p.weights_gb} GB",
                secondary_text=f"${p.price_usd} on a {p.media}",
                primary_cta=CtaAction(
                    label="View", selection={"action": "view", "sku": p.sku}, primary=True
                ),
            )
            for p in CATALOG.values()
        ],
    )


def _detail_card(p: Product) -> DetailCardPayload:
    return DetailCardPayload(
        title=p.name,
        summary_rows=[
            DetailSummaryRow(label="Media", value=p.media),
            DetailSummaryRow(label="Price", value=f"${p.price_usd}"),
            DetailSummaryRow(label="Weights", value=f"{p.weights_gb} GB, official release"),
            DetailSummaryRow(label="License", value=p.license),
            DetailSummaryRow(label="Source", value=p.repo),
        ],
        ctas=[
            CtaAction(
                label=f"Choose for ${p.price_usd}",
                selection={"action": "review", "sku": p.sku},
                primary=True,
            ),
            CtaAction(label="See all models", selection={"action": "browse"}),
        ],
    )


def browse(intro: str = "Open model weights on physical media. Which one would you like?") -> dict:
    lines = [intro, ""]
    lines += [
        f"- **{p.name}** ({p.tagline.lower()}): {p.weights_gb} GB on a {p.media}, **${p.price_usd}**"
        for p in CATALOG.values()
    ]
    lines += ["", 'Tap a model, or reply "buy Qwen" or "buy DeepSeek".']
    return _reply("\n".join(lines), _catalog_card())


def view(p: Product) -> dict:
    return _reply(
        f"**{p.name}** on a {p.media}: **${p.price_usd}**\n\n"
        f"{p.weights_gb} GB of official weights from `{p.repo}`, {p.license} license.\n\n"
        f'Tap to choose it, or reply "buy {p.sku}".',
        _detail_card(p),
    )


def review(p: Product, sender: str) -> dict:
    _PENDING[sender] = p.sku
    _PENDING.move_to_end(sender)
    while len(_PENDING) > _MAX_PENDING:
        _PENDING.popitem(last=False)
    card = ReviewCardPayload(
        title="Review your pick",
        summary_rows=[
            ReviewSummaryRow(label="Model", value=p.name),
            ReviewSummaryRow(label="Media", value=p.media),
            ReviewSummaryRow(label="Price", value=f"${p.price_usd}"),
            ReviewSummaryRow(label="Status", value="Preview only, checkout not open yet"),
        ],
        approve_cta=CtaAction(
            label="Confirm pick", selection={"action": "confirm", "sku": p.sku}, primary=True
        ),
        reject_cta=CtaAction(label="Back", selection={"action": "browse"}),
    )
    return _reply(
        f"Your pick: **{p.name}** on a {p.media}, **${p.price_usd}**.\n\n"
        'Checkout isn\'t open yet, so this is a preview. Tap Confirm or reply "confirm".',
        card,
    )


def confirm(p: Product, sender: str) -> dict:
    _PENDING.pop(sender, None)
    LOGGER.info("Interest confirmed: sku=%s", p.sku)
    return _reply(
        f"You picked **{p.name}** on a {p.media} for **${p.price_usd}**.\n\n{NOT_OPEN}\n\n"
        f"The same weights are free to download at https://huggingface.co/{p.repo}."
    )


def handle_selection(selection: dict, sender: str) -> dict:
    action = selection.get("action")
    product = CATALOG.get(str(selection.get("sku", "")))
    if product and action == "view":
        return view(product)
    if product and action == "review":
        return review(product, sender)
    if product and action == "confirm":
        return confirm(product, sender)
    _PENDING.pop(sender, None)
    return browse()


async def handle_text(text: str, sender: str, history: list[dict[str, str]] | None = None) -> dict:
    selection = parse_text_selection(text)
    if selection is not None:
        return handle_selection(selection, sender)
    if _CONFIRM.match(text) and sender in _PENDING:
        return confirm(CATALOG[_PENDING[sender]], sender)
    if _BROWSE.match(text):
        return browse()

    lowered = text.lower()
    mentioned = [p for p in CATALOG.values() if any(k in lowered for k in p.keywords)]
    only = mentioned[0] if len(mentioned) == 1 else None
    if only and "?" not in text:
        if _BUY.search(text):
            return review(only, sender)
        if len(text.split()) <= 3:
            return view(only)

    try:
        answer = await asyncio.to_thread(
            complete_sync, text, system_prompt=SYSTEM_PROMPT, history=history
        )
    except Exception as exc:
        LOGGER.error("LLM answer failed: %s: %s", type(exc).__name__, exc)
        return browse("I can't answer that right now, but here is what we offer:")
    card = _detail_card(only) if only else _catalog_card()
    return _reply(answer["text"], card, answer["model"], answer["latency_ms"])
