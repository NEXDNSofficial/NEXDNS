#!/usr/bin/env python3
"""Patch the NEXDNS source archive with the requested NEX PLUS entry and disabled checkout."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: patch_nexdns.py <extracted-project-root>")

root = Path(sys.argv[1]).resolve()
home = root / "app/src/main/java/com/example/ui/screens/HomeScreen.kt"
plus = root / "app/src/main/java/com/example/ui/screens/NexPlusScreen.kt"
strings_en = root / "app/src/main/res/values/strings.xml"
strings_fa = root / "app/src/main/res/values-fa/strings.xml"

for path in (home, plus, strings_en, strings_fa):
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")

home_text = home.read_text(encoding="utf-8")
start_marker = "            // NEX PLUS entry pill"
end_marker = "            // Shield quick pill"
if "home_free_badge" not in home_text:
    start = home_text.find(start_marker)
    end = home_text.find(end_marker, start + 1)
    if start < 0 or end < 0:
        raise SystemExit("Could not locate the Home FREE/NEX PLUS pill section.")
    replacement = """            // Keep the FREE badge visible and separate from the premium entry point.
            Surface(
                shape = RoundedCornerShape(999.dp),
                color = NexPlusPurple.copy(alpha = 0.14f),
                border = BorderStroke(1.dp, NexPlusPurple.copy(alpha = 0.6f)),
                modifier = Modifier.testTag("home_free_badge")
            ) {
                Text(
                    text = stringResource(R.string.home_free_pill),
                    modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp),
                    style = MaterialTheme.typography.labelSmall,
                    color = NexPlusPurple,
                    maxLines = 1
                )
            }

            // Separate NEX PLUS shortcut opens the existing subscription screen.
            Surface(
                shape = RoundedCornerShape(999.dp),
                color = if (isPlus) NexPlusGold.copy(alpha = 0.18f) else NexPlusPurple.copy(alpha = 0.14f),
                border = BorderStroke(
                    1.dp,
                    if (isPlus) NexPlusGold.copy(alpha = 0.8f) else NexPlusPurple.copy(alpha = 0.55f)
                ),
                modifier = Modifier
                    .clip(RoundedCornerShape(999.dp))
                    .clickable(onClick = onOpenNexPlus)
                    .testTag("home_plus_pill")
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.Filled.WorkspacePremium,
                        contentDescription = stringResource(R.string.nav_nex_plus),
                        tint = if (isPlus) NexPlusGold else NexPlusPurple,
                        modifier = Modifier.size(15.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(
                        text = stringResource(R.string.nav_nex_plus),
                        style = MaterialTheme.typography.labelSmall,
                        color = if (isPlus) NexPlusGold else MaterialTheme.colorScheme.onSurface,
                        maxLines = 1
                    )
                }
            }

"""
    home_text = home_text[:start] + replacement + home_text[end:]
    home.write_text(home_text, encoding="utf-8")

plus_text = plus.read_text(encoding="utf-8")
if "NEX_PLUS_PAYMENTS_ENABLED" not in plus_text:
    plus_text = plus_text.replace(
        "@OptIn(\n",
        "private const val NEX_PLUS_PAYMENTS_ENABLED = false\n\n@OptIn(\n",
        1,
    )
plus_text = plus_text.replace(
    "if (!uiState.isPaymentGatewayConfigured) {",
    "if (!NEX_PLUS_PAYMENTS_ENABLED || !uiState.isPaymentGatewayConfigured) {",
    1,
)
plus_text = plus_text.replace(
    "if (gatewayDialogPlan != null) {",
    "if (gatewayDialogPlan != null && NEX_PLUS_PAYMENTS_ENABLED) {",
    1,
)
plan_marker = "private fun PlanCard("
plan_index = plus_text.find(plan_marker)
if plan_index < 0:
    raise SystemExit("Could not locate PlanCard in NexPlusScreen.kt.")
prefix, plan_section = plus_text[:plan_index], plus_text[plan_index:]
plan_section = plan_section.replace(
    "                Button(\n                    onClick = onPurchase,\n",
    "                Button(\n                    onClick = onPurchase,\n                    enabled = NEX_PLUS_PAYMENTS_ENABLED,\n",
    1,
)
plan_section = plan_section.replace(
    "                OutlinedButton(\n                    onClick = onPurchase,\n",
    "                OutlinedButton(\n                    onClick = onPurchase,\n                    enabled = NEX_PLUS_PAYMENTS_ENABLED,\n",
    1,
)
if "enabled = NEX_PLUS_PAYMENTS_ENABLED" not in plan_section:
    raise SystemExit("Could not disable the subscription purchase buttons.")
plus.write_text(prefix + plan_section, encoding="utf-8")

def update_string_file(path: Path, name: str, value: str) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r'(<string\s+name="' + re.escape(name) + r'">).*?(</string>)',
        re.DOTALL,
    )
    text, count = pattern.subn(lambda m: m.group(1) + value + m.group(2), text, count=1)
    if count != 1:
        raise SystemExit(f"Could not update string resource {name} in {path}.")
    path.write_text(text, encoding="utf-8")

translations = {
    "values": {
        "plus_gateway_title": "Payment status",
        "plus_gateway_unconfigured": "Online payments are currently unavailable. Premium purchases are temporarily disabled. You can subscribe when online payments become available.",
        "plus_gateway_dialog_title": "Payments temporarily unavailable",
        "plus_gateway_dialog_body": "Online payments are currently unavailable. Premium purchases are temporarily disabled. Please try again after online payments are enabled.",
        "plus_purchase_cta": "Coming Soon",
        "plus_renew_cta": "Coming Soon",
    },
    "values-fa": {
        "plus_gateway_title": "وضعیت پرداخت",
        "plus_gateway_unconfigured": "پرداخت آنلاین فعلاً در دسترس نیست. امکان خرید اشتراک پرمیوم در حال حاضر فعال نیست. پس از فعال‌شدن پرداخت آنلاین، می‌توانید اشتراک خود را خریداری کنید.",
        "plus_gateway_dialog_title": "پرداخت فعلاً در دسترس نیست",
        "plus_gateway_dialog_body": "پرداخت آنلاین فعلاً در دسترس نیست. امکان خرید اشتراک پرمیوم در حال حاضر فعال نیست. لطفاً پس از فعال‌شدن پرداخت آنلاین دوباره تلاش کنید.",
        "plus_purchase_cta": "به‌زودی",
        "plus_renew_cta": "به‌زودی",
    },
}
for name, value in translations["values"].items():
    update_string_file(strings_en, name, value)
for name, value in translations["values-fa"].items():
    update_string_file(strings_fa, name, value)

# Final safety checks: the premium page remains reachable, checkout is disabled,
# and the visible payment copy no longer exposes internal gateway implementation details.
home_check = home.read_text(encoding="utf-8")
plus_check = plus.read_text(encoding="utf-8")
fa_check = strings_fa.read_text(encoding="utf-8")
en_check = strings_en.read_text(encoding="utf-8")
assert "home_free_badge" in home_check and "home_plus_pill" in home_check
assert "enabled = NEX_PLUS_PAYMENTS_ENABLED" in plus_check
assert "gatewayDialogPlan != null && NEX_PLUS_PAYMENTS_ENABLED" in plus_check
assert "پرداخت آنلاین فعلاً در دسترس نیست" in fa_check
assert "Online payments are currently unavailable" in en_check
print("NEX PLUS home shortcut added; all premium purchase actions are disabled.")
