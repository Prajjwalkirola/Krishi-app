package com.example.krishi_app.voice

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.media.AudioManager
import android.os.Bundle
import android.speech.tts.TextToSpeech
import com.example.krishi_app.BuildConfig
import java.util.Locale

class PhoneTtsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != ACTION_SPEAK) {
            return
        }
        val text = intent.getStringExtra(EXTRA_TEXT)?.trim().orEmpty()
        if (text.isEmpty()) {
            return
        }
        val token = intent.getStringExtra(EXTRA_TOKEN)?.trim().orEmpty()
        if (token != BuildConfig.KRISHI_TTS_TOKEN) {
            return
        }
        val languageTag = intent.getStringExtra(EXTRA_LANG)?.trim().orEmpty().ifEmpty { "hi-IN" }
        val stream = intent.getStringExtra(EXTRA_STREAM)?.trim().orEmpty().ifEmpty { "music" }
        val mode = intent.getStringExtra(EXTRA_MODE)?.trim().orEmpty().ifEmpty { "normal" }
        val speaker = intent.getBooleanExtra(EXTRA_SPEAKER, stream.lowercase(Locale.ROOT) != "voice_call")
        val flush = intent.getBooleanExtra(EXTRA_FLUSH, true)
        val rate = intent.getFloatExtra(EXTRA_RATE, 1.0f).coerceIn(0.5f, 1.5f)
        val pitch = intent.getFloatExtra(EXTRA_PITCH, 1.0f).coerceIn(0.5f, 1.5f)

        PhoneTtsEngine.speak(
            context.applicationContext,
            text,
            languageTag,
            stream,
            mode,
            speaker,
            flush,
            rate,
            pitch,
        )
    }

    companion object {
        const val ACTION_SPEAK = "com.krishi.voice.SPEAK"
        const val EXTRA_TEXT = "text"
        const val EXTRA_TOKEN = "token"
        const val EXTRA_LANG = "lang"
        const val EXTRA_STREAM = "stream"
        const val EXTRA_MODE = "mode"
        const val EXTRA_SPEAKER = "speaker"
        const val EXTRA_FLUSH = "flush"
        const val EXTRA_RATE = "rate"
        const val EXTRA_PITCH = "pitch"
    }
}

private data class SpeakRequest(
    val text: String,
    val languageTag: String,
    val stream: String,
    val mode: String,
    val speaker: Boolean,
    val flush: Boolean,
    val rate: Float,
    val pitch: Float,
)

private object PhoneTtsEngine {
    private var tts: TextToSpeech? = null
    private var ready = false
    private var pending: SpeakRequest? = null
    private var appContext: Context? = null
    private val lock = Any()

    fun speak(
        context: Context,
        text: String,
        languageTag: String,
        stream: String,
        mode: String,
        speaker: Boolean,
        flush: Boolean,
        rate: Float,
        pitch: Float,
    ) {
        synchronized(lock) {
            appContext = context.applicationContext
            val request = SpeakRequest(text, languageTag, stream, mode, speaker, flush, rate, pitch)
            val existing = tts
            if (existing == null) {
                pending = request
                tts = TextToSpeech(context) { status ->
                    synchronized(lock) {
                        ready = status == TextToSpeech.SUCCESS
                        if (!ready) {
                            return@synchronized
                        }
                        pending?.let { doSpeak(it) }
                        pending = null
                    }
                }
                return
            }

            if (!ready) {
                pending = request
                return
            }
            doSpeak(request)
        }
    }

    private fun doSpeak(request: SpeakRequest) {
        val engine = tts ?: return
        val context = appContext
        val audioManager = context?.getSystemService(Context.AUDIO_SERVICE) as? AudioManager
        val streamType = when (request.stream.lowercase(Locale.ROOT)) {
            "voice", "voice_call", "call", "incall" -> AudioManager.STREAM_VOICE_CALL
            else -> AudioManager.STREAM_MUSIC
        }

        val modeType = when (request.mode.lowercase(Locale.ROOT)) {
            "in_call" -> AudioManager.MODE_IN_CALL
            "in_communication" -> AudioManager.MODE_IN_COMMUNICATION
            else -> AudioManager.MODE_NORMAL
        }

        // Keep speaker path loud so caller can hear clearly over GSM uplink.
        runCatching {
            audioManager?.mode = modeType
            audioManager?.isSpeakerphoneOn = request.speaker
            audioManager?.isMicrophoneMute = false
            val maxMusic = audioManager?.getStreamMaxVolume(AudioManager.STREAM_MUSIC) ?: 0
            if (maxMusic > 0) {
                audioManager?.setStreamVolume(AudioManager.STREAM_MUSIC, maxMusic, 0)
            }
            val maxVoice = audioManager?.getStreamMaxVolume(AudioManager.STREAM_VOICE_CALL) ?: 0
            if (maxVoice > 0) {
                audioManager?.setStreamVolume(AudioManager.STREAM_VOICE_CALL, maxVoice, 0)
            }
            engine.setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(
                        if (streamType == AudioManager.STREAM_VOICE_CALL) {
                            AudioAttributes.USAGE_VOICE_COMMUNICATION
                        } else {
                            AudioAttributes.USAGE_MEDIA
                        }
                    )
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build()
            )
        }

        val preferredLocale = Locale.forLanguageTag(request.languageTag)
        val localeStatus = engine.setLanguage(preferredLocale)
        if (localeStatus < TextToSpeech.LANG_AVAILABLE) {
            engine.setLanguage(Locale("hi", "IN"))
        }
        engine.setSpeechRate(request.rate)
        engine.setPitch(request.pitch)
        val params = Bundle().apply {
            putFloat(TextToSpeech.Engine.KEY_PARAM_VOLUME, 1.0f)
            putString(
                TextToSpeech.Engine.KEY_PARAM_STREAM,
                streamType.toString()
            )
        }
        val utteranceId = "krishi_${System.currentTimeMillis()}"
        if (request.flush) {
            runCatching { engine.stop() }
        }
        val queueMode = if (request.flush) TextToSpeech.QUEUE_FLUSH else TextToSpeech.QUEUE_ADD
        engine.speak(request.text, queueMode, params, utteranceId)
    }
}
