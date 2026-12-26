package com.pamisvpn.app.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** پالت «کریستال سیاه» */
object Pamis {
    val Black0 = Color(0xFF030305)
    val Black1 = Color(0xFF08090D)
    val Ice = Color(0xFF8FE9FF)
    val Violet = Color(0xFFB69CFF)
    val Green = Color(0xFF39FFB0)
    val Red = Color(0xFFFF3B52)
    val Amber = Color(0xFFFFC857)
    val TextHi = Color(0xFFF2F6FF)
    val TextLo = Color(0xFF8A93A8)
}

@Composable
fun PamisTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Pamis.Ice, background = Pamis.Black0, surface = Pamis.Black1,
            onSurface = Pamis.TextHi, onBackground = Pamis.TextHi,
        ),
        content = content,
    )
}

private fun DrawScope.facet(a: Offset, b: Offset, c: Offset, alpha: Float) {
    val path = Path().apply { moveTo(a.x, a.y); lineTo(b.x, b.y); lineTo(c.x, c.y); close() }
    drawPath(path, Brush.linearGradient(listOf(Color.White.copy(alpha), Color.Transparent), start = a, end = c))
    drawPath(path, Color.White.copy(alpha * 0.6f), style = Stroke(1f))
}

/** پس‌زمینه: سیاه عمیق + هاله‌های نورِ یخی/بنفش + وجه‌های کریستالی */
@Composable
fun CrystalBackground(content: @Composable BoxScope.() -> Unit) {
    Box(
        Modifier
            .fillMaxSize()
            .background(Brush.verticalGradient(listOf(Color(0xFF05060A), Pamis.Black0, Color(0xFF07080F))))
            .drawBehind {
                val w = size.width
                val h = size.height
                drawCircle(
                    Brush.radialGradient(listOf(Pamis.Ice.copy(0.18f), Color.Transparent), Offset(w * 0.1f, h * 0.05f), w * 0.9f),
                    radius = w * 0.9f, center = Offset(w * 0.1f, h * 0.05f)
                )
                drawCircle(
                    Brush.radialGradient(listOf(Pamis.Violet.copy(0.14f), Color.Transparent), Offset(w * 0.95f, h * 0.42f), w * 0.8f),
                    radius = w * 0.8f, center = Offset(w * 0.95f, h * 0.42f)
                )
                drawCircle(
                    Brush.radialGradient(listOf(Pamis.Ice.copy(0.08f), Color.Transparent), Offset(w * 0.2f, h * 0.95f), w * 0.8f),
                    radius = w * 0.8f, center = Offset(w * 0.2f, h * 0.95f)
                )
                facet(Offset(0f, h * 0.12f), Offset(w * 0.7f, 0f), Offset(w * 0.45f, h * 0.3f), 0.05f)
                facet(Offset(w, h * 0.2f), Offset(w * 0.4f, h * 0.35f), Offset(w, h * 0.6f), 0.04f)
                facet(Offset(0f, h * 0.55f), Offset(w * 0.55f, h * 0.7f), Offset(0f, h * 0.9f), 0.04f)
                facet(Offset(w, h * 0.75f), Offset(w * 0.3f, h), Offset(w, h), 0.05f)
            },
        content = content,
    )
}

/** کارت شیشه‌ای براق: گرادیان نیمه‌شفاف + هایلایت بالا + حاشیه نوری */
@Composable
fun GlassCard(
    modifier: Modifier = Modifier,
    tint: Color = Color.White,
    borderTint: Color? = null,
    shape: Shape = RoundedCornerShape(24.dp),
    onClick: (() -> Unit)? = null,
    contentPadding: PaddingValues = PaddingValues(16.dp),
    content: @Composable BoxScope.() -> Unit,
) {
    val border = BorderStroke(
        1.dp,
        Brush.linearGradient(
            listOf(
                (borderTint ?: Color.White).copy(alpha = if (borderTint != null) 0.9f else 0.42f),
                Color.White.copy(0.04f),
                (borderTint ?: Color.White).copy(alpha = if (borderTint != null) 0.45f else 0.16f),
            )
        )
    )
    var m = modifier
        .clip(shape)
        .background(Brush.verticalGradient(listOf(tint.copy(0.11f), tint.copy(0.025f))))
        .drawBehind {
            // بازتاب نور روی نیمه بالایی شیشه
            drawRect(Brush.verticalGradient(listOf(Color.White.copy(0.09f), Color.Transparent), endY = size.height * 0.5f))
        }
        .border(border, shape)
    if (onClick != null) {
        val src = remember { MutableInteractionSource() }
        m = m.clickable(interactionSource = src, indication = null, onClick = onClick)
    }
    Box(m.padding(contentPadding), content = content)
}

@Composable
fun GlassButton(text: String, modifier: Modifier = Modifier, accent: Color = Pamis.Ice, enabled: Boolean = true, onClick: () -> Unit) {
    GlassCard(
        modifier = modifier,
        tint = accent,
        borderTint = accent.copy(alpha = if (enabled) 0.8f else 0.2f),
        shape = RoundedCornerShape(18.dp),
        onClick = if (enabled) onClick else null,
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp),
    ) {
        Text(
            text, color = if (enabled) Pamis.TextHi else Pamis.TextLo, fontSize = 13.sp,
            fontWeight = FontWeight.SemiBold, modifier = Modifier.align(Alignment.Center),
        )
    }
}

/** LED وضعیت با هاله نورانی */
@Composable
fun StatusLed(color: Color, modifier: Modifier = Modifier) {
    Canvas(modifier.size(18.dp)) {
        val c = center
        drawCircle(Brush.radialGradient(listOf(color.copy(0.55f), Color.Transparent), c, size.minDimension / 2), radius = size.minDimension / 2)
        drawCircle(color, radius = size.minDimension * 0.24f)
        drawCircle(Color.White.copy(0.7f), radius = size.minDimension * 0.08f, center = Offset(c.x - 2f, c.y - 2f))
    }
}
