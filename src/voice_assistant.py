"""Feature 4: Browser-only Web Speech API Voice Assistant widget (zero server audio)."""

from __future__ import annotations

import json
import streamlit.components.v1 as components


def render_voice_controls(summary_to_read: str = "", widget_id: str = "pt_voice") -> None:
    """Render lightweight push-to-talk SpeechRecognition + speechSynthesis controls."""
    safe_summary = json.dumps((summary_to_read or "")[:500])
    html_code = f"""
    <div id="{widget_id}" style="font-family:Inter,sans-serif;border:1px solid #E3E6EF;border-radius:10px;padding:10px 12px;background:#FFFFFF;color:#0F172A;font-size:13px;">
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;">
        <button id="micBtn" type="button" style="background:#4F46E5;color:#fff;border:none;border-radius:6px;padding:6px 12px;font-weight:600;cursor:pointer;">
          Start Mic (en-IN)
        </button>
        <button id="speakBtn" type="button" style="background:#EEF0FF;color:#4F46E5;border:1px solid #C7D2FE;border-radius:6px;padding:6px 10px;font-weight:600;cursor:pointer;">
          Read Answer Aloud
        </button>
        <button id="stopSpeakBtn" type="button" style="background:#F1F3F9;color:#334155;border:1px solid #CBD5E1;border-radius:6px;padding:6px 10px;font-weight:500;cursor:pointer;">
          Stop
        </button>
        <label style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#5B6478;cursor:pointer;">
          <input id="muteToggle" type="checkbox" /> Mute speech
        </label>
        <span id="voiceStatus" style="font-size:12px;color:#5B6478;margin-left:auto;">Ready</span>
      </div>
      <div id="transcriptWrap" style="margin-top:8px;display:none;">
        <div style="font-size:11px;color:#5B6478;margin-bottom:3px;">Live transcript (edit or copy into question box):</div>
        <input id="transcriptBox" type="text" style="width:100%;box-sizing:border-box;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:13px;" />
      </div>
      <div style="margin-top:6px;font-size:11px;color:#64748B;">
        Voice is processed by your browser; PlaceTrends stores no audio.
      </div>
    </div>
    <script>
      (function() {{
        const micBtn = document.getElementById('micBtn');
        const speakBtn = document.getElementById('speakBtn');
        const stopBtn = document.getElementById('stopSpeakBtn');
        const muteEl = document.getElementById('muteToggle');
        const statusEl = document.getElementById('voiceStatus');
        const wrapEl = document.getElementById('transcriptWrap');
        const boxEl = document.getElementById('transcriptBox');
        const summaryText = {safe_summary};

        muteEl.checked = localStorage.getItem('pt_voice_muted') === 'true';
        muteEl.addEventListener('change', () => {{
          localStorage.setItem('pt_voice_muted', muteEl.checked ? 'true' : 'false');
          if (muteEl.checked && 'speechSynthesis' in window) window.speechSynthesis.cancel();
        }});

        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRec) {{
          micBtn.style.display = 'none';
          statusEl.textContent = 'Voice works in Chrome/Edge';
        }} else {{
          let activeRec = null;
          function startRec(lang, triedFallback) {{
            const rec = new SpeechRec();
            rec.lang = lang;
            rec.interimResults = true;
            rec.maxAlternatives = 1;
            activeRec = rec;
            statusEl.textContent = 'Listening (' + lang + ')...';
            wrapEl.style.display = 'block';

            rec.onresult = (ev) => {{
              let txt = '';
              for (let i = 0; i < ev.results.length; i++) txt += ev.results[i][0].transcript;
              boxEl.value = txt.trim();
            }};
            rec.onerror = (ev) => {{
              if (ev.error === 'language-unavailable' && !triedFallback) {{
                startRec('en-US', true);
                return;
              }}
              const msgs = {{
                'not-allowed': 'Microphone permission denied.',
                'no-speech': 'No speech detected. Please try again.',
                'audio-capture': 'Microphone unavailable or noisy input.',
              }};
              statusEl.textContent = msgs[ev.error] || ('Voice error: ' + ev.error);
            }};
            rec.onend = () => {{
              if (statusEl.textContent.startsWith('Listening')) statusEl.textContent = 'Transcript ready';
            }};
            rec.start();
          }}
          micBtn.addEventListener('click', () => {{
            try {{ startRec('en-IN', false); }} catch (e) {{ statusEl.textContent = 'Could not start mic.'; }}
          }});
        }}

        speakBtn.addEventListener('click', () => {{
          if (muteEl.checked) {{ statusEl.textContent = 'Audio is muted'; return; }}
          if (!('speechSynthesis' in window)) {{ statusEl.textContent = 'Speech output unavailable'; return; }}
          if (!summaryText) {{ statusEl.textContent = 'No answer to read yet'; return; }}
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance(summaryText);
          u.lang = 'en-IN';
          window.speechSynthesis.speak(u);
          statusEl.textContent = 'Reading answer...';
        }});

        stopBtn.addEventListener('click', () => {{
          if ('speechSynthesis' in window) window.speechSynthesis.cancel();
          statusEl.textContent = 'Stopped';
        }});
      }})();
    </script>
    """
    components.html(html_code, height=138)
