"use client";

import React from "react";
import { Share2, Network, CircleDot } from "lucide-react";

export const KnowledgeGraph: React.FC = () => {
  const nodes = [
    { name: "DocMind-M", type: "Model", color: "bg-blue-500" },
    { name: "Hierarchical Memory (HLM)", type: "Architecture", color: "bg-purple-500" },
    { name: "Graph Conditioning (GC)", type: "Module", color: "bg-indigo-500" },
    { name: "Evidence Decoder (EAD)", type: "Decoder", color: "bg-emerald-500" },
    { name: "QASPER Benchmark", type: "Dataset", color: "bg-amber-500" },
  ];

  return (
    <div className="flex flex-col h-full bg-surface border border-border rounded-xl overflow-hidden shadow-2xl p-4">
      <div className="flex items-center justify-between border-b border-border pb-3 mb-4">
        <div className="flex items-center space-x-2">
          <Network className="w-5 h-5 text-purple-400" />
          <span className="font-semibold text-slate-200 text-sm">Knowledge Graph Traversal</span>
        </div>
        <span className="text-xs text-slate-400 font-mono">Neo4j Active Subgraph</span>
      </div>

      <div className="flex-1 bg-background/60 border border-border/80 rounded-lg p-6 flex flex-col justify-center items-center relative overflow-hidden">
        <div className="flex flex-wrap items-center justify-center gap-6 max-w-md z-10">
          {nodes.map((n, i) => (
            <div
              key={i}
              className="flex items-center space-x-2 bg-surface/90 border border-border p-3 rounded-xl shadow-lg hover:border-blue-500/50 transition-all cursor-pointer"
            >
              <div className={`w-3 h-3 rounded-full ${n.color}`} />
              <div>
                <div className="text-xs font-semibold text-slate-100">{n.name}</div>
                <div className="text-[10px] text-slate-400 font-mono">{n.type}</div>
              </div>
            </div>
          ))}
        </div>

        {/* Ambient SVG connecting lines */}
        <svg className="absolute inset-0 w-full h-full pointer-events-none opacity-20 stroke-blue-400 stroke-1">
          <line x1="20%" y1="30%" x2="50%" y2="50%" />
          <line x1="80%" y1="30%" x2="50%" y2="50%" />
          <line x1="30%" y1="70%" x2="50%" y2="50%" />
          <line x1="70%" y1="70%" x2="50%" y2="50%" />
        </svg>
      </div>

      <div className="pt-3 text-[11px] text-slate-500 flex justify-between">
        <span>5 Entities Extracted via GLiNER</span>
        <span>4 Semantic Relations Mapped</span>
      </div>
    </div>
  );
};
