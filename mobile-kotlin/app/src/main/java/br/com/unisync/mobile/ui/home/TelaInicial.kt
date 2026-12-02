package br.com.unisync.mobile.ui.home

import android.animation.ValueAnimator
import android.media.MediaPlayer
import android.net.Uri
import android.widget.VideoView
import androidx.compose.foundation.Image
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.*
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import br.com.unisync.mobile.R

private val tinta = Color(0xFF242336)
private val violeta = Color(0xFF564A99)
private val fonteTitulo = FontFamily(
    Font(R.font.inter_semibold, FontWeight.SemiBold),
    Font(R.font.inter_medium_italic, FontWeight.Medium, FontStyle.Italic)
)

@Composable
private fun LogoAnimada() {
    var exibindoVideo by remember { mutableStateOf(false) }
    Box(Modifier.size(224.dp).semantics { contentDescription = "UniSync" }) {
        if (ValueAnimator.areAnimatorsEnabled()) {
            AndroidView(
                modifier = Modifier.fillMaxSize(),
                factory = { contexto ->
                    VideoView(contexto).apply {
                        setOnPreparedListener { player ->
                            player.isLooping = true
                            player.setVolume(0f, 0f)
                            start()
                        }
                        setOnInfoListener { _, evento, _ ->
                            if (evento == MediaPlayer.MEDIA_INFO_VIDEO_RENDERING_START) exibindoVideo = true
                            false
                        }
                        setOnErrorListener { _, _, _ -> exibindoVideo = false; true }
                        setVideoURI(Uri.parse("android.resource://${contexto.packageName}/${R.raw.unisync}"))
                    }
                },
                onRelease = { it.stopPlayback() }
            )
        }
        if (!exibindoVideo) Image(painterResource(R.drawable.logo_unisync), null, Modifier.fillMaxSize())
    }
}

@Composable
fun TelaInicial(aoEntrar: () -> Unit, aoCadastrar: (professor: Boolean) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxSize().background(Color.White).safeDrawingPadding()) {
        val altura = maxHeight
        Column(
            Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).heightIn(min = altura),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(Modifier.weight(1f))
            Column(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 24.dp, vertical = 20.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                LogoAnimada()
                Text(
                    buildAnnotatedString {
                        append("Veja na ")
                        withStyle(SpanStyle(color = violeta, fontWeight = FontWeight.Medium, fontStyle = FontStyle.Italic)) {
                            append("prática.")
                        }
                    },
                    modifier = Modifier.semantics { heading() },
                    color = tinta, fontFamily = fonteTitulo, fontWeight = FontWeight.SemiBold,
                    fontSize = 40.sp, lineHeight = 44.sp, letterSpacing = (-1.6).sp,
                    textAlign = TextAlign.Center
                )
                Spacer(Modifier.height(12.dp))
                Text(
                    "Suas turmas, oportunidades e tarefas em um só lugar.",
                    modifier = Modifier.widthIn(max = 310.dp),
                    color = Color(0xFF515565), textAlign = TextAlign.Center,
                    fontSize = 17.sp, lineHeight = 24.sp
                )
            }
            Spacer(Modifier.weight(1f))
            Column(
                Modifier.widthIn(max = 520.dp).fillMaxWidth()
                    .background(Color(0xFFF5F3FC), RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp))
                    .padding(horizontal = 24.dp, vertical = 24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Button(
                    onClick = aoEntrar, modifier = Modifier.fillMaxWidth().heightIn(min = 54.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = tinta, contentColor = Color.White)
                ) { Text("Entrar na minha conta", fontWeight = FontWeight.SemiBold) }
                Spacer(Modifier.height(20.dp))
                Text("Criar uma conta", color = tinta, fontWeight = FontWeight.SemiBold)
                Spacer(Modifier.height(8.dp))
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    for ((rotulo, professor) in listOf("Sou aluno" to false, "Sou professor" to true)) {
                        OutlinedButton(
                            onClick = { aoCadastrar(professor) },
                            modifier = Modifier.weight(1f).heightIn(min = 50.dp),
                            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 10.dp),
                            colors = ButtonDefaults.outlinedButtonColors(containerColor = Color.White, contentColor = tinta)
                        ) { Text(rotulo, textAlign = TextAlign.Center) }
                    }
                }
            }
        }
    }
}
