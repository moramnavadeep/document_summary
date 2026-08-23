"use client";

import React from "react";
import { FileCheck, AlertTriangle, ShieldCheck, Bookmark } from "lucide-react";

interface SummaryCardProps {
  title: string;
  summaryMarkdown: string;
  keyRisks?: string[];
  citations?: string[];
}

export const SummaryCard: React.FC<SummaryCardProps> = ({
  title,
  summaryMarkdown,
  keyRisks = [
    "Hardware allocation requires minimum 24GB VRAM for unquantized 131k context inference.",
    "OCR accuracy degrades if scanned DPI drops below 150.",
  ],
  citations = ["[Page 1, Paragraph 1]", "[Page 4, Paragraph 2]"],
}) => {
  return (
    <div className="bg-surface border border-border rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-border pb-3">
        <div className="flex items-center space-x-2">
          <FileCheck className="w-5 h-5 text-emerald-400" />
          <h3 className="font-semibold text-slate-100 text-sm">{title || "Executive Document Synthesis"}</h3>
        </div>
        <span className="text-[11px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2 py-0.5 rounded">
          Confidence: High (94%)
        </span>
      </div>

      <div className="text-sm text-slate-300 leading-relaxed space-y-2">
        <p>{summaryMarkdown}</p>
      </div>

      {keyRisks && keyRisks.length > 0 && (
        <div className="bg-background/80 border border-border rounded-lg p-3 space-y-2">
          <div className="flex items-center space-x-1.5 text-amber-400 text-xs font-semibold">
            <AlertTriangle className="w-4 h-4" />
            <span>Identified Operational & Architectural Constraints</span>
          </div>
          <ul className="text-xs text-slate-300 space-y-1 list-disc list-inside">
            {keyRisks.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="flex items-center justify-between pt-2 text-xs text-slate-400 border-t border-border">
        <span className="flex items-center">
          <ShieldCheck className="w-4 h-4 text-blue-400 mr-1" />
          {citations.length} Grounded Citations
        </span>
        <div className="flex space-x-1">
          {citations.map((c, i) => (
            <span key={i} className="bg-slate-800 text-slate-300 px-1.5 py-0.5 rounded text-[10px] font-mono">
              {c}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};
