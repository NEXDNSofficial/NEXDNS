#!/usr/bin/env python3
"""Apply the NEX PLUS / disabled-payment UI patch to the extracted NEXDNS project."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: patch_nexdns.py <extracted-project-root>")

root = Path(sys.argv[1]).resolve()
home = root / "app/src/main/java/com/example/ui/screens/HomeScreen.kt"
app = root / "app/src/main/java/com/example/ui/NexDnsApp.kt"
premium = root / "app/src/main/java/com/example/ui/screens/PremiumScreen.kt"

for required in (home, app):
    if not required.is_file():
        raise SystemExit(f"Required source file not found: {required}")

home_text = home.read_text(encoding="utf-8")
if "home_nex_plus_button" not in home_text:
    home_text = home_text.replace(
        "import androidx.compose.foundation.layout.padding\n",
        "import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.PaddingValues\n",
        1,
    )
    home_text = home_text.replace(
        "import androidx.compose.material.icons.filled.Speed\n",
        "import androidx.compose.material.icons.filled.Speed\nimport androidx.compose.material.icons.filled.Star\n",
        1,
    )
    home_text = home_text.replace(
        "import androidx.compose.ui.Alignment\n",
        "import androidx.compose.ui.Alignment\nimport androidx.compose.ui.graphics.Color\n",
        1,
    )
    home_text = home_text.replace(
        "    onOpenExplore: () -> Unit,\n",
        "    onOpenExplore: () -> Unit,\n    onOpenPremium: () -> Unit,\n",
        1,
    )
    anchor = """        }

        Spacer(modifier = Modifier.height(14.dp))

        // Central Holographic Glass Sphere + Orbital Rings + Crystalline Core"""
    replacement = """        }

        // FREE status and direct NEX PLUS access, kept together near the top of Home.
        Spacer(modifier = Modifier.height(10.dp))
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.End,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Surface(
                shape = RoundedCornerShape(999.dp),
                color = Color(0xFF8B5CF6).copy(alpha = 0.16f),
                border = BorderStroke(1.dp, Color(0xFF9B7BFF).copy(alpha = 0.8f))
            ) {
                Text(
                    text = "FREE",
                    modifier = Modifier.padding(horizontal = 13.dp, vertical = 8.dp),
                    style = MaterialTheme.typography.labelMedium,
                    color = Color(0xFFC4A7FF)
                )
            }
            Spacer(modifier = Modifier.width(8.dp))
            OutlinedButton(
                onClick = onOpenPremium,
                shape = RoundedCornerShape(999.dp),
                border = BorderStroke(1.dp, Color(0xFFFFC857)),
                colors = ButtonDefaults.outlinedButtonColors(contentColor = Color(0xFFFFD477)),
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 7.dp),
                modifier = Modifier.testTag("home_nex_plus_button")
            ) {
                Icon(
                    imageVector = Icons.Filled.Star,
                    contentDescription = null,
                    modifier = Modifier.size(15.dp)
                )
                Spacer(modifier = Modifier.width(6.dp))
                Text("NEX PLUS", style = MaterialTheme.typography.labelMedium)
            }
        }

        Spacer(modifier = Modifier.height(14.dp))

        // Central Holographic Glass Sphere + Orbital Rings + Crystalline Core"""
    if anchor not in home_text:
        raise SystemExit("Could not find HomeScreen top-bar insertion point; no files were changed.")
    home_text = home_text.replace(anchor, replacement, 1)
    home.write_text(home_text, encoding="utf-8")

premium_source = r'''package com.example.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp

private val PremiumGold = Color(0xFFFFC857)
private val PremiumPurple = Color(0xFF9B7BFF)

@Composable
fun PremiumScreen(onBack: () -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "←",
                color = PremiumGold,
                style = MaterialTheme.typography.headlineSmall,
                modifier = Modifier
                    .padding(end = 14.dp)
                    .then(Modifier)
            )
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = "NEX PLUS",
                    style = MaterialTheme.typography.headlineMedium,
                    color = PremiumGold,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "اشتراک ویژه NEXDNS",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            androidx.compose.material3.TextButton(onClick = onBack) {
                Text("بازگشت / Back")
            }
        }

        Text(
            text = "امکانات ویژه با اشتراک NEX PLUS",
            style = MaterialTheme.typography.titleLarge,
            color = MaterialTheme.colorScheme.onBackground
        )
        Text(
            text = "Premium features with NEX PLUS",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )

        PlanCard("یک ماهه / 1 Month", "۵۹٬۰۰۰ تومان / Toman 59,000")
        PlanCard("سه ماهه / 3 Months", "۱۵۹٬۰۰۰ تومان / Toman 159,000")
        PlanCard("شش ماهه / 6 Months", "۲۷۹٬۰۰۰ تومان / Toman 279,000")
        PlanCard("یک ساله / 12 Months", "۴۴۹٬۰۰۰ تومان / Toman 449,000")

        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(18.dp),
            color = MaterialTheme.colorScheme.surface.copy(alpha = 0.9f),
            border = BorderStroke(1.dp, PremiumGold.copy(alpha = 0.65f))
        ) {
            Column(
                modifier = Modifier.padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    text = "پرداخت آنلاین فعلاً در دسترس نیست.",
                    style = MaterialTheme.typography.titleMedium,
                    color = MaterialTheme.colorScheme.onSurface,
                    fontWeight = FontWeight.Bold,
                    textAlign = TextAlign.Center
                )
                Text(
                    text = "امکان خرید اشتراک پرمیوم در حال حاضر فعال نیست. پس از فعال‌شدن درگاه پرداخت، می‌توانید اشتراک خود را خریداری کنید.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    textAlign = TextAlign.Center
                )
                Text(
                    text = "Online payments are currently unavailable. Premium purchases will be enabled once the payment gateway is ready.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    textAlign = TextAlign.Center
                )
                Button(
                    onClick = {},
                    enabled = false,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("پرداخت / Pay — به‌زودی / Coming soon")
                }
            }
        }
        Spacer(modifier = Modifier.height(8.dp))
    }
}

@Composable
private fun PlanCard(title: String, price: String) {
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.86f),
        border = BorderStroke(1.dp, PremiumPurple.copy(alpha = 0.42f))
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 15.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            Text(
                text = price,
                style = MaterialTheme.typography.bodyMedium,
                color = PremiumGold,
                fontWeight = FontWeight.SemiBold
            )
        }
    }
}
'''
if not premium.exists():
    premium.parent.mkdir(parents=True, exist_ok=True)
    premium.write_text(premium_source, encoding="utf-8")

app_text = app.read_text(encoding="utf-8")
if "PremiumScreen" not in app_text:
    app_text = app_text.replace(
        "import com.example.ui.screens.ProfileScreen\n",
        "import com.example.ui.screens.ProfileScreen\nimport com.example.ui.screens.PremiumScreen\n",
        1,
    )
    app_text = app_text.replace(
        "if (!useNavigationRail) {",
        'if (!useNavigationRail && currentRoute != "premium") {',
        1,
    )
    app_text = app_text.replace(
        "if (useNavigationRail) {",
        'if (useNavigationRail && currentRoute != "premium") {',
        1,
    )
    app_text = app_text.replace(
        "                                            onOpenExplore = { navigateToTab(NexDnsRoute.Explore.route) }\n",
        "                                            onOpenExplore = { navigateToTab(NexDnsRoute.Explore.route) },\n                                            onOpenPremium = { navController.navigate(\"premium\") }\n",
        1,
    )
    anchor = """                                    composable(NexDnsRoute.Profile.route) {
                                        ProfileScreen("""
    premium_route = """                                    composable("premium") {
                                        PremiumScreen(onBack = { navController.popBackStack() })
                                    }
                                    composable(NexDnsRoute.Profile.route) {
                                        ProfileScreen("""
    if anchor not in app_text:
        raise SystemExit("Could not find navigation insertion point; no files were changed.")
    app_text = app_text.replace(anchor, premium_route, 1)
    app.write_text(app_text, encoding="utf-8")

# Fail fast if the requested behavior was not inserted.
home_check = home.read_text(encoding="utf-8")
app_check = app.read_text(encoding="utf-8")
premium_check = premium.read_text(encoding="utf-8")
assert "home_nex_plus_button" in home_check
assert "onOpenPremium" in home_check and 'composable("premium")' in app_check
assert "پرداخت آنلاین فعلاً در دسترس نیست" in premium_check
assert "enabled = false" in premium_check
print("NEX PLUS entry point and disabled-payment screen patched successfully.")
