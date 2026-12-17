import React, { useState } from 'react';
import { Sparkles, Minus, X, Mic, Paperclip, Send, MessageSquare } from 'lucide-react';
import GlassCard from './GlassCard';
import RobotMascot from '../assets/RobotMascot';
import { QUICK_CHIPS, getAIResponse } from '../data/mockData';

export default function AIChatPanel() {
  const [minimized, setMinimized] = useState(false);
  const [closed, setClosed] = useState(false);
  const [input, setInput] = useState('');
  const [typing, setTyping] = useState(false);
  const [listening, setListening] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: "Hello Yashaswini! 👋 I'm your PlaceTrends AI Agent. Ask me anything about placements, companies, departments or salaries!",
    },
  ]);

  if (closed) {
    return (
      <button
        type="button"
        onClick={() => setClosed(false)}
        className="fixed bottom-5 right-5 z-50 flex items-center gap-2 rounded-full bg-gradient-to-r from-purple-600 to-blue-500 px-4 py-3 text-xs font-semibold text-white shadow-xl shadow-purple-500/40"
      >
        <MessageSquare className="h-4 w-4" />
        <span>Open PlaceTrends AI</span>
      </button>
    );
  }

  async function sendQuery(text) {
    const q = (text || '').trim();
    if (!q) return;
    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    setInput('');
    setTyping(true);
    const reply = await getAIResponse(q);
    setTyping(false);
    setMessages((prev) => [...prev, { role: 'assistant', text: reply }]);
  }

  function handleVoice() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      setMessages((prev) => [...prev, { role: 'assistant', text: 'Voice recognition works in Chrome or Edge. Please type your question below.' }]);
      return;
    }
    const rec = new SR();
    rec.lang = 'en-IN';
    setListening(true);
    rec.onresult = (e) => {
      const transcript = e.results?.[0]?.[0]?.transcript || '';
      setListening(false);
      if (transcript) sendQuery(transcript);
    };
    rec.onerror = () => setListening(false);
    rec.onend = () => setListening(false);
    rec.start();
  }

  return (
    <GlassCard hover={false} className="flex h-full flex-col justify-between p-4 border-purple-500/30">
      <div>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-purple-400" />
            <div>
              <div className="flex items-center gap-2 text-xs font-bold text-white">
                <span>PlaceTrends AI Agent</span>
                <span className="inline-flex items-center gap-1 text-[10px] font-medium text-green-400">
                  <span className="h-1.5 w-1.5 rounded-full bg-green-400" /> Online
                </span>
              </div>
              <div className="text-[10px] text-slate-400">Your smart assistant for placement insights</div>
            </div>
          </div>
          <div className="flex items-center gap-1 text-slate-400">
            <button type="button" onClick={() => setMinimized((v) => !v)} aria-label="Minimize" className="rounded p-1 hover:bg-white/10">
              <Minus className="h-3.5 w-3.5" />
            </button>
            <button type="button" onClick={() => setClosed(true)} aria-label="Close" className="rounded p-1 hover:bg-white/10">
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>

        {!minimized && (
          <>
            <div className="my-3 flex justify-center">
              <RobotMascot size={84} />
            </div>

            <div className="max-h-56 space-y-2 overflow-y-auto pr-1">
              {messages.map((m, idx) => (
                <div
                  key={idx}
                  className={`rounded-xl px-3 py-2 text-xs leading-relaxed ${
                    m.role === 'user'
                      ? 'ml-6 bg-gradient-to-r from-purple-600 to-blue-500 text-white'
                      : 'bg-white/95 text-slate-800'
                  }`}
                >
                  {m.text}
                </div>
              ))}
              {typing && <div className="text-[11px] italic text-cyan-300">PlaceTrends AI is thinking...</div>}
            </div>

            <div className="mt-3 space-y-1.5">
              {QUICK_CHIPS.map((chip) => (
                <button
                  key={chip}
                  type="button"
                  onClick={() => sendQuery(chip)}
                  className="w-full rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-left text-[11px] text-slate-200 transition hover:border-purple-400/50 hover:bg-white/10"
                >
                  {chip}
                </button>
              ))}
            </div>
          </>
        )}
      </div>

      {!minimized && (
        <div className="mt-3 space-y-2.5">
          <div className="rounded-xl border border-purple-500/30 bg-gradient-to-b from-purple-900/30 to-blue-900/20 p-3 text-center">
            <div className="mb-2 flex items-center justify-center gap-2">
              <div className="flex items-center gap-1">
                {[12, 20, 28, 16].map((h, i) => (
                  <span key={i} className="wave-bar w-1 rounded-full bg-cyan-400" style={{ height: `${h}px`, animationDelay: `${i * 0.15}s` }} />
                ))}
              </div>
              <button
                type="button"
                onClick={handleVoice}
                aria-label="Tap to speak"
                className={`flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-r from-purple-500 to-pink-500 text-white shadow-lg shadow-purple-500/40 ${
                  listening ? 'animate-pulse ring-4 ring-cyan-400/50' : ''
                }`}
              >
                <Mic className="h-4 w-4" />
              </button>
              <div className="flex items-center gap-1">
                {[16, 28, 20, 12].map((h, i) => (
                  <span key={i} className="wave-bar w-1 rounded-full bg-purple-400" style={{ height: `${h}px`, animationDelay: `${i * 0.15}s` }} />
                ))}
              </div>
            </div>
            <div className="text-xs font-semibold text-white">{listening ? 'Listening...' : 'Tap to speak'}</div>
            <div className="text-[10px] text-slate-400">I&apos;ll listen...</div>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendQuery(input);
            }}
            className="flex items-center gap-1.5 rounded-xl border border-white/10 bg-white/5 px-2.5 py-1.5"
          >
            <Paperclip className="h-4 w-4 text-slate-400 shrink-0" />
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your query..."
              className="w-full bg-transparent text-xs text-white placeholder:text-slate-400 focus:outline-none"
            />
            <button
              type="submit"
              aria-label="Send"
              className="flex h-7 w-7 items-center justify-center rounded-lg bg-gradient-to-r from-purple-600 to-blue-500 text-white shrink-0"
            >
              <Send className="h-3.5 w-3.5" />
            </button>
          </form>
        </div>
      )}
    </GlassCard>
  );
}
