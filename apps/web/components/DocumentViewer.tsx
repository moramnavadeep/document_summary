"use client";

import React from "react";
import { FileText, Layers, Hash, BookOpen } from "lucide-react";

interface DocumentViewerProps {
  documentTitle: string;
  totalPages: number;
  activePage: number;
  onPageChange: (page: number) => void;
}

export const DocumentViewer: React.FC<DocumentViewerProps> = ({
  documentTitle,
  totalPages,
  activePage,
  onPageChange,
}) => {
  return (
    <div className="flex flex-col h-full bg-surface border border-border rounded-xl overflow-hidden shadow-2xl">
      {/* Header Bar */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-border bg-surface/80 backdrop-blur-md">
        <div className="flex items-center space-x-2">
          <FileText className="w-5 h-5 text-blue-400" />
          <span className="font-semibold text-slate-200 text-sm truncate max-w-xs">{documentTitle || "Select Document"}</span>
        </div>
        <div className="flex items-center space-x-2 text-xs text-slate-400">
          <span>Page {activePage} of {totalPages || 1}</span>
          <div className="flex space-x-1">
            <button
              onClick={() => onPageChange(Math.max(1, activePage - 1))}
              className="px-2 py-1 bg-background hover:bg-slate-800 rounded border border-border"
            >
              Prev
            </button>
            <button
              onClick={() => onPageChange(Math.min(totalPages || 1, activePage + 1))}
              className="px-2 py-1 bg-background hover:bg-slate-800 rounded border border-border"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      {/* PDF / Page Rendering Canvas */}
      <div className="flex-1 p-6 overflow-y-auto bg-background/50 flex items-center justify-center">
        <div className="w-full max-w-2xl bg-surface border border-border rounded-lg p-8 shadow-lg min-h-[500px] flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-border pb-3 mb-6">
              <span className="text-xs font-mono text-blue-400 uppercase tracking-wider">DocMind HLM Page Segment #{activePage}</span>
              <span className="text-xs text-slate-500">Domain: Scientific / Technical</span>
            </div>
            <h2 className="text-xl font-bold text-slate-100 mb-4">1. Architectural Specification & Empirical Validation</h2>
            <p className="text-slate-300 leading-relaxed text-sm mb-4">
              The proposed system applies Hierarchical Landmark Memory (HLM) combined with Graph Conditioning (GC).
              By factoring the multi-tier representations into explicit document-native memory pools, linear sequence complexity is maintained across long document corpora.
            </p>
            <div className="p-4 bg-background border border-border rounded-md font-mono text-xs text-slate-400 my-4">
              [Table 1: Benchmark Accuracy on QASPER and LongBench Tasks]
              <br />
              - DocMind-M (7B): 56.4 F1 (Evidence Recall: 87.5%)
              <br />
              - Baseline 7B: 48.2 F1 (Evidence Recall: 64.1%)
            </div>
          </div>

          <div className="pt-4 border-t border-border flex items-center justify-between text-xs text-slate-500">
            <span>Evidence Pointer Anchors Active</span>
            <span>Grounding Score: 0.94</span>
          </div>
        </div>
      </div>
    </div>
  );
};
