"""Curated colour palettes and outfit combinations for shadeAI.

Every suggestion is framed as a thoughtful starting point rather than a strict rule.
"""

from __future__ import annotations

from typing import Any


PALETTES_BY_UNDERTONE: dict[str, dict[str, Any]] = {
    "Warm": {
        "season_hint": "Sunlit & Earthy",
        "summary": (
            "Golden, earthy, and terracotta-kissed tones tend to echo warm undertones "
            "effortlessly, while muted olives and warm creams balance the look."
        ),
        "colours": [
            # Core shades
            {"name": "Clay Rose", "hex": "#C5795D", "category": "Core", "note": "Softly warms the complexion without overpowering."},
            {"name": "Golden Hour", "hex": "#D1A45E", "category": "Core", "note": "A sun-baked ochre that brings natural radiance."},
            {"name": "Terracotta Rust", "hex": "#B76449", "category": "Core", "note": "Grounded earthiness ideal for tops and outerwear."},
            {"name": "Spiced Apricot", "hex": "#D88C6A", "category": "Core", "note": "Fresh, approachable warmth for daytime wear."},
            # Complementary shades
            {"name": "Garden Sage", "hex": "#697968", "category": "Complementary", "note": "Muted green that cools warm skin just enough."},
            {"name": "Warm Olive", "hex": "#70785D", "category": "Complementary", "note": "Versatile botanical neutral for trousers or jackets."},
            {"name": "Moss Pine", "hex": "#4B5D4E", "category": "Complementary", "note": "Rich forest tone for structured silhouettes."},
            {"name": "Honey Mustard", "hex": "#C48F3B", "category": "Complementary", "note": "Pairs naturally with olive and denim."},
            # Contrasting shades
            {"name": "Deep Teal", "hex": "#2B5B64", "category": "Contrasting", "note": "Striking cool-warm contrast that makes warm tones glow."},
            {"name": "Peacock Petrol", "hex": "#1F4E5F", "category": "Contrasting", "note": "Statement evening shade with balanced warmth."},
            {"name": "Aubergine Plum", "hex": "#5C3A4D", "category": "Contrasting", "note": "Velvety depth for festive or formal dressing."},
            {"name": "Cobalt Ink", "hex": "#2E4A78", "category": "Contrasting", "note": "Crisp blue contrast for effortless polish."},
            # Everyday neutrals
            {"name": "Soft Linen", "hex": "#EEE1CE", "category": "Neutral", "note": "Creamy off-white that feels softer than stark white."},
            {"name": "Roasted Camel", "hex": "#B38A62", "category": "Neutral", "note": "Classic tailoring tone for coats and bags."},
            {"name": "Espresso Bark", "hex": "#4A3528", "category": "Neutral", "note": "Warm dark brown alternative to harsh black."},
            {"name": "Oatmeal Sand", "hex": "#D6CBB8", "category": "Neutral", "note": "Easy everyday base for layering."},
        ],
    },
    "Cool": {
        "season_hint": "Crisp & Luminous",
        "summary": (
            "Berry, slate blue, emerald, and cool taupe shades harmonise naturally with "
            "cool undertones, offering clarity without feeling washed out."
        ),
        "colours": [
            # Core shades
            {"name": "Dusty Berry", "hex": "#9E4F6B", "category": "Core", "note": "Lifts cool skin with a refined rosy richness."},
            {"name": "Periwinkle Mist", "hex": "#7D8CC4", "category": "Core", "note": "Airy cool blue ideal for shirts and knitwear."},
            {"name": "Rosewood Mauve", "hex": "#A86C78", "category": "Core", "note": "Soft muted rose for everyday elegance."},
            {"name": "Lavender Slate", "hex": "#8B80A6", "category": "Core", "note": "Gentle violet undertone that feels modern."},
            # Complementary shades
            {"name": "Emerald Pine", "hex": "#2D6A5E", "category": "Complementary", "note": "Cool jewel green with quiet confidence."},
            {"name": "Seafoam Eucalyptus", "hex": "#7BA098", "category": "Complementary", "note": "Fresh coastal green for relaxed silhouettes."},
            {"name": "Cerulean Blue", "hex": "#3B6FA0", "category": "Complementary", "note": "Clean, crisp blue that flatters in natural light."},
            {"name": "Glacier Mint", "hex": "#A7C7BF", "category": "Complementary", "note": "Light refreshing accent for warm-weather layers."},
            # Contrasting shades
            {"name": "Crimson Wine", "hex": "#7E2B3E", "category": "Contrasting", "note": "Dramatic blue-based red for evening focus."},
            {"name": "Midnight Sapphire", "hex": "#213659", "category": "Contrasting", "note": "Sharp contrast without overpowering cool skin."},
            {"name": "Orchid Plum", "hex": "#6E3B6E", "category": "Contrasting", "note": "Vibrant jewel accent for occasions and traditional wear."},
            {"name": "Soft Lemon", "hex": "#DFD48C", "category": "Contrasting", "note": "Cool-leaning pastel yellow for fresh contrast."},
            # Everyday neutrals
            {"name": "Crisp Chalk", "hex": "#F4F4F1", "category": "Neutral", "note": "Clean bright white for shirting and tees."},
            {"name": "Cool Taupe", "hex": "#999491", "category": "Neutral", "note": "Balanced grey-brown that pairs with berries and blues."},
            {"name": "Charcoal Slate", "hex": "#363B42", "category": "Neutral", "note": "Tailored dark neutral softer than jet black."},
            {"name": "Silver Pebble", "hex": "#C8CACE", "category": "Neutral", "note": "Light neutral ideal for knits and trousers."},
        ],
    },
    "Neutral": {
        "season_hint": "Balanced & Adaptable",
        "summary": (
            "Sitting comfortably between warm and cool, neutral undertones can play across "
            "jade, dusty rose, soft camel, and slate—focusing on soft-to-medium clarity."
        ),
        "colours": [
            # Core shades
            {"name": "Jade Sage", "hex": "#5E8476", "category": "Core", "note": "Equilibrium between warm olive and cool emerald."},
            {"name": "Blush Terracotta", "hex": "#C07C72", "category": "Core", "note": "Balanced rose-clay that feels natural year-round."},
            {"name": "Teal Lagoon", "hex": "#3B7A80", "category": "Core", "note": "Universal blue-green that flatters nearly every light."},
            {"name": "Soft Fig", "hex": "#855C6D", "category": "Core", "note": "Muted plum-brown with understated warmth."},
            # Complementary shades
            {"name": "Cornflower Blue", "hex": "#5D7BA6", "category": "Complementary", "note": "Calm blue that pairs cleanly with warm or cool accents."},
            {"name": "Pistachio Moss", "hex": "#8E9B76", "category": "Complementary", "note": "Earthy yet fresh green for relaxed layers."},
            {"name": "Spiced Coral", "hex": "#CE796B", "category": "Complementary", "note": "Lively mid-tone coral without harsh neon."},
            {"name": "Muted Ochre", "hex": "#C9A56B", "category": "Complementary", "note": "Soft golden touch for scarves, knits, and trims."},
            # Contrasting shades
            {"name": "Burgundy Mulberry", "hex": "#6E2E3F", "category": "Contrasting", "note": "Rich berry-red statement for evenings."},
            {"name": "Deep Navy", "hex": "#233249", "category": "Contrasting", "note": "Crisp dark anchor for formal and smart casual looks."},
            {"name": "Marigold Dusk", "hex": "#D09145", "category": "Contrasting", "note": "Warm pop of contrast against navy or charcoal."},
            {"name": "Forest Spruce", "hex": "#2A4D45", "category": "Contrasting", "note": "Deep botanical contrast for outerwear."},
            # Everyday neutrals
            {"name": "Warm Alabaster", "hex": "#F1ECE1", "category": "Neutral", "note": "Easy cream-white that avoids starkness."},
            {"name": "Mushroom Greige", "hex": "#A59E94", "category": "Neutral", "note": "Bridge neutral combining warm beige and cool grey."},
            {"name": "Cocoa Ink", "hex": "#433B38", "category": "Neutral", "note": "Grounded dark neutral for structured staples."},
            {"name": "Stone Linen", "hex": "#D8D2C7", "category": "Neutral", "note": "Light relaxed base for shirts and trousers."},
        ],
    },
}


DEPTH_ADJUSTMENT_NOTES: dict[str, str] = {
    "Fair": "Softer mid-tones and gentle contrast often highlight delicate features without overwhelming.",
    "Light": "Light-to-medium saturation shades feel effortless, with deeper tones great as crisp accents.",
    "Medium": "Rich mid-tones and balanced earth or jewel hues bring out natural dimension.",
    "Tan": "Vibrant warm or jewel-toned colours and creamy light neutrals create luminous contrast.",
    "Deep": "Bold jewel tones, warm golds, crisp creams, and saturated earth shades shine beautifully.",
}


OUTFIT_SUGGESTIONS: list[dict[str, Any]] = [
    # WARM OUTFITS
    {
        "id": "warm-casual-1",
        "title": "Sunday Linen & Olive",
        "undertone": "Warm",
        "occasion": "Casual",
        "description": "Relaxed daytime pairing mixing creamy linen with grounded botanical olive.",
        "pieces": [
            {"item": "Relaxed Shirt", "colour": "Soft Linen", "hex": "#EEE1CE"},
            {"item": "Chino Trousers", "colour": "Warm Olive", "hex": "#70785D"},
            {"item": "Leather Loafers / Belt", "colour": "Roasted Camel", "hex": "#B38A62"},
        ],
        "tip": "Roll the sleeves and add warm tortoise or brass details.",
    },
    {
        "id": "warm-formal-1",
        "title": "Espresso & Golden Tailoring",
        "undertone": "Warm",
        "occasion": "Formal",
        "description": "A softer, richer alternative to stark black-and-white suiting.",
        "pieces": [
            {"item": "Structured Blazer", "colour": "Espresso Bark", "hex": "#4A3528"},
            {"item": "Silk Blouse / Dress Shirt", "colour": "Soft Linen", "hex": "#EEE1CE"},
            {"item": "Pocket Square / Scarf", "colour": "Golden Hour", "hex": "#D1A45E"},
        ],
        "tip": "Espresso tailoring keeps sharp definition while harmonising with golden undertones.",
    },
    {
        "id": "warm-traditional-1",
        "title": "Terracotta & Sage Festive",
        "undertone": "Warm",
        "occasion": "Traditional Wear",
        "description": "Earthy terracotta paired with sage embroidery for weddings and celebrations.",
        "pieces": [
            {"item": "Kurta / Saree / Tunic", "colour": "Terracotta Rust", "hex": "#B76449"},
            {"item": "Dupatta / Stole", "colour": "Garden Sage", "hex": "#697968"},
            {"item": "Bottoms / Trim", "colour": "Soft Linen", "hex": "#EEE1CE"},
        ],
        "tip": "Antique gold or matte bronze accents tie the warm terracotta and sage together.",
    },
    {
        "id": "warm-everyday-1",
        "title": "Clay Knit & Deep Teal",
        "undertone": "Warm",
        "occasion": "Everyday Styling",
        "description": "High-contrast warm-meets-cool pairing for effortless everyday polish.",
        "pieces": [
            {"item": "Fine Knit / Top", "colour": "Clay Rose", "hex": "#C5795D"},
            {"item": "Wide-Leg Trousers", "colour": "Deep Teal", "hex": "#2B5B64"},
            {"item": "Everyday Tote", "colour": "Oatmeal Sand", "hex": "#D6CBB8"},
        ],
        "tip": "Deep teal grounds clay rose so the look feels balanced from morning to dinner.",
    },
    # COOL OUTFITS
    {
        "id": "cool-casual-1",
        "title": "Periwinkle & Crisp Chalk",
        "undertone": "Cool",
        "occasion": "Casual",
        "description": "Fresh, breezy weekend combination with clean blue clarity.",
        "pieces": [
            {"item": "Oversized Poplin Shirt", "colour": "Periwinkle Mist", "hex": "#7D8CC4"},
            {"item": "Straight Denim / Trousers", "colour": "Crisp Chalk", "hex": "#F4F4F1"},
            {"item": "Canvas Sneakers / Bag", "colour": "Cool Taupe", "hex": "#999491"},
        ],
        "tip": "Silver or brushed steel accessories echo the cool crispness.",
    },
    {
        "id": "cool-formal-1",
        "title": "Midnight Slate & Berry",
        "undertone": "Cool",
        "occasion": "Formal",
        "description": "Sharp office or evening tailoring lifted by a muted berry accent.",
        "pieces": [
            {"item": "Tailored Suit / Jacket", "colour": "Charcoal Slate", "hex": "#363B42"},
            {"item": "Inner Top / Tie", "colour": "Dusty Berry", "hex": "#9E4F6B"},
            {"item": "Crisp Layer", "colour": "Crisp Chalk", "hex": "#F4F4F1"},
        ],
        "tip": "Charcoal slate gives modern structure without the heaviness of flat black.",
    },
    {
        "id": "cool-traditional-1",
        "title": "Emerald & Silver Orchid",
        "undertone": "Cool",
        "occasion": "Traditional Wear",
        "description": "Cool jewel tones tailored for festive evenings and formal gatherings.",
        "pieces": [
            {"item": "Kurta / Lehenga / Gown", "colour": "Emerald Pine", "hex": "#2D6A5E"},
            {"item": "Dupatta / Drape", "colour": "Orchid Plum", "hex": "#6E3B6E"},
            {"item": "Trim / Footwear", "colour": "Silver Pebble", "hex": "#C8CACE"},
        ],
        "tip": "Oxidised silver, pearl, or white-gold jewellery complements jewel greens and plums.",
    },
    {
        "id": "cool-everyday-1",
        "title": "Eucalyptus & Taupe Layers",
        "undertone": "Cool",
        "occasion": "Everyday Styling",
        "description": "Calm monochromatic-adjacent neutrals with a gentle coastal green highlight.",
        "pieces": [
            {"item": "Cardigan / Jacket", "colour": "Seafoam Eucalyptus", "hex": "#7BA098"},
            {"item": "Everyday Tee", "colour": "Crisp Chalk", "hex": "#F4F4F1"},
            {"item": "Tailored Trousers", "colour": "Cool Taupe", "hex": "#999491"},
        ],
        "tip": "Works seamlessly across seasons when you want calm, low-effort polish.",
    },
    # NEUTRAL OUTFITS
    {
        "id": "neutral-casual-1",
        "title": "Jade & Stone Weekend",
        "undertone": "Neutral",
        "occasion": "Casual",
        "description": "Balanced jade green paired with stone linen for easy daytime styling.",
        "pieces": [
            {"item": "Relaxed Overshirt", "colour": "Jade Sage", "hex": "#5E8476"},
            {"item": "Base Tee", "colour": "Warm Alabaster", "hex": "#F1ECE1"},
            {"item": "Relaxed Trousers", "colour": "Stone Linen", "hex": "#D8D2C7"},
        ],
        "tip": "Mix matte gold and silver freely—neutral undertones bridge both metals.",
    },
    {
        "id": "neutral-formal-1",
        "title": "Deep Navy & Blush Clay",
        "undertone": "Neutral",
        "occasion": "Formal",
        "description": "Timeless navy suiting softened by blush terracotta near the face.",
        "pieces": [
            {"item": "Tailored Blazer", "colour": "Deep Navy", "hex": "#233249"},
            {"item": "Blouse / Shirt", "colour": "Blush Terracotta", "hex": "#C07C72"},
            {"item": "Trousers / Skirt", "colour": "Mushroom Greige", "hex": "#A59E94"},
        ],
        "tip": "Blush terracotta softens navy while keeping the silhouette boardroom-ready.",
    },
    {
        "id": "neutral-traditional-1",
        "title": "Mulberry & Marigold Dusk",
        "undertone": "Neutral",
        "occasion": "Traditional Wear",
        "description": "Rich berry tones brightened with warm dusk marigold for festive occasions.",
        "pieces": [
            {"item": "Kurta / Saree / Ensemble", "colour": "Burgundy Mulberry", "hex": "#6E2E3F"},
            {"item": "Stole / Border Accent", "colour": "Marigold Dusk", "hex": "#D09145"},
            {"item": "Base Layer", "colour": "Warm Alabaster", "hex": "#F1ECE1"},
        ],
        "tip": "Champagne gold accents keep the warm-cool balance harmonious.",
    },
    {
        "id": "neutral-everyday-1",
        "title": "Lagoon Teal & Cocoa Ink",
        "undertone": "Neutral",
        "occasion": "Everyday Styling",
        "description": "Dependable daily uniform pairing rich teal with deep cocoa-brown.",
        "pieces": [
            {"item": "Everyday Top / Polo", "colour": "Teal Lagoon", "hex": "#3B7A80"},
            {"item": "Structured Bottoms", "colour": "Cocoa Ink", "hex": "#433B38"},
            {"item": "Outer Layer", "colour": "Stone Linen", "hex": "#D8D2C7"},
        ],
        "tip": "Teal lagoon works equally well under overcast skies and indoor office light.",
    },
]


def get_palette_for_undertone(undertone: str) -> dict[str, Any]:
    """Return the palette bundle for Warm, Cool, or Neutral (defaults to Neutral)."""
    key = undertone.strip().capitalize() if undertone else "Neutral"
    if key not in PALETTES_BY_UNDERTONE:
        key = "Neutral"
    return {"undertone": key, **PALETTES_BY_UNDERTONE[key]}


def get_outfits(undertone: str | None = None, occasion: str | None = None) -> list[dict[str, Any]]:
    """Filter outfit suggestions by undertone and/or occasion."""
    results = OUTFIT_SUGGESTIONS
    if undertone and undertone.lower() != "all":
        results = [o for o in results if o["undertone"].lower() == undertone.lower()]
    if occasion and occasion.lower() != "all":
        results = [o for o in results if o["occasion"].lower() == occasion.lower()]
    return results


def get_depth_note(depth: str) -> str:
    """Return a gentle styling tip for the estimated skin depth."""
    return DEPTH_ADJUSTMENT_NOTES.get(
        depth,
        "Explore lighter and deeper variations within your palette to see what feels most like you.",
    )
