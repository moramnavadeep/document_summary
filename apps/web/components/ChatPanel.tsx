"use client";

import React, { useState } from "react";
import { Send, Sparkles, ShieldCheck, Compass, MessageSquare } from "lucide-react";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  evidence_citations?: string[];
}

export const ChatPanel: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "init",
      role: "assistant",
      content:
        "Hello! I am DocMind. Ask me any question or request a structured risk summary across your documents. All claims will be grounded with exact page citations.",
      evidence_citations: [],
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSend = () => {
    if (!input.trim() || loading) return;

    const userMsg: Message = { id: String(Date.now()), role: "user", content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    setTimeout(() => {
      const assistantMsg: Message = {
        id: String(Date.now() + 1),
        role: "assistant",
        content:
          "The document establishes that Hierarchical Landmark Memory reduces KV cache memory consumption to 3.75 GB for 131k context lengths, enabling single-GPU inference.",
        evidence_citations: ["[Page 1, Paragraph 2]", "[Table 1]"],
      };
      setMessages((prev) => [...prev, assistantMsg]);
      setLoading(false);
    }, 800);
  };

  return (
    <div className="flex flex-col h-full bg-surface border border-border rounded-xl overflow-hidden shadow-2xl">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-border bg-surface/80">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-5 h-5 text-blue-400" />
          <span className="font-semibold text-slate-200 text-sm">DocMind AI Assistant</span>
        </div>
        <span className="text-xs bg-blue-500/10 text-blue-400 px-2 py-0.5 rounded-full border border-blue-500/20 font-mono">
          DocMind-M (7B)
        </span>
      </div>

      {/* Messages Feed */}
      <div className="flex-1 p-4 overflow-y-auto space-y-4">
        {messages.map((m) => (
          <div
            key={m.id}
            className={`flex flex-col ${m.role === "user" ? "items-end" : "items-start"}`}
          >
            <div
              className={`max-w-[85%] rounded-2xl p-4 text-sm leading-relaxed ${
                m.role === "user"
                  ? "bg-blue-600 text-white rounded-br-none"
                  : "bg-background border border-border text-slate-200 rounded-bl-none shadow-md"
              }`}
            >
              <p>{m.content}</p>

              {m.evidence_citations && m.evidence_citations.length > 0 && (
                <div className="mt-3 pt-3 border-t border-border/50 flex flex-wrap gap-1.5">
                  <span className="text-[11px] text-slate-400 flex items-center mr-1">
                    <ShieldCheck className="w-3.5 h-3.5 text-emerald-400 mr-1" /> Evidence:
                  </span>
                  {m.evidence_citations.map((c, i) => (
                    <span
                      key={i}
                      className="text-[11px] bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 px-2 py-0.5 rounded cursor-pointer hover:bg-emerald-500/20"
                    >
                      {c}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center space-x-2 text-slate-500 text-xs py-2">
            <div className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
            <span>DocMind is traversing Knowledge Graph & Grounding Evidence...</span>
          </div>
        )}
      </div>

      {/* Input */}
      <div className="p-3 border-t border-border bg-surface/50">
        <div className="flex items-center bg-background border border-border rounded-xl px-3 py-2 focus-within:border-blue-500 transition-colors">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="Ask anything about the uploaded documents..."
            className="flex-1 bg-transparent text-sm text-slate-100 placeholder-slate-500 focus:outline-none"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim()}
            className="p-1.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white rounded-lg transition-colors ml-2"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
