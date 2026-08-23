"use client";

import React, { useState } from "react";
import {
  FileText,
  UploadCloud,
  Network,
  Sparkles,
  Layers,
  Search,
  BookOpen,
  Settings,
  FolderArchive,
  BarChart3,
} from "lucide-react";
import { DocumentViewer } from "../components/DocumentViewer";
import { ChatPanel } from "../components/ChatPanel";
import { KnowledgeGraph } from "../components/KnowledgeGraph";
import { SummaryCard } from "../components/SummaryCard";

export default function WorkspacePage() {
  const [activeTab, setActiveTab] = useState<"workspace" | "graph" | "summary">("workspace");
  const [selectedDoc, setSelectedDoc] = useState("DocMind_Technical_Report.pdf");
  const [activePage, setActivePage] = useState(1);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-background text-slate-100">
      {/* 1. Left Sidebar Navigation */}
      <div className="w-64 bg-surface border-r border-border flex flex-col justify-between p-4">
        <div className="space-y-6">
          {/* Brand Header */}
          <div className="flex items-center space-x-3 px-2">
            <div className="w-8 h-8 rounded-xl bg-blue-600 flex items-center justify-center font-bold text-white shadow-lg shadow-blue-500/30">
              D
            </div>
            <div>
              <h1 className="font-bold text-base tracking-tight text-white">DocMind</h1>
              <p className="text-[11px] text-slate-400 font-mono">Document Intelligence</p>
            </div>
          </div>

          {/* Navigation Links */}
          <div className="space-y-1">
            <button
              onClick={() => setActiveTab("workspace")}
              className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg text-sm transition-all ${
                activeTab === "workspace"
                  ? "bg-blue-600/10 text-blue-400 font-medium border border-blue-500/20"
                  : "text-slate-400 hover:bg-slate-800/50 hover:text-slate-200"
              }`}
            >
              <BookOpen className="w-4 h-4" />
              <span>Document Workspace</span>
            </button>

            <button
              onClick={() => setActiveTab("graph")}
              className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg text-sm transition-all ${
                activeTab === "graph"
                  ? "bg-blue-600/10 text-blue-400 font-medium border border-blue-500/20"
                  : "text-slate-400 hover:bg-slate-800/50 hover:text-slate-200"
              }`}
            >
              <Network className="w-4 h-4" />
              <span>Knowledge Graph</span>
            </button>

            <button
              onClick={() => setActiveTab("summary")}
              className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg text-sm transition-all ${
                activeTab === "summary"
                  ? "bg-blue-600/10 text-blue-400 font-medium border border-blue-500/20"
                  : "text-slate-400 hover:bg-slate-800/50 hover:text-slate-200"
              }`}
            >
              <BarChart3 className="w-4 h-4" />
              <span>Executive Syntheses</span>
            </button>
          </div>

          {/* Document Repository List */}
          <div className="space-y-2 pt-4 border-t border-border">
            <div className="flex items-center justify-between text-xs text-slate-400 px-2 font-medium">
              <span>DOCUMENT REPOSITORY</span>
              <span className="bg-slate-800 px-1.5 py-0.5 rounded text-[10px]">3</span>
            </div>

            <div className="space-y-1">
              {[
                "DocMind_Technical_Report.pdf",
                "GraphRAG_Empirical_Study.pdf",
                "Qwen2.5_Benchmark_Analysis.pdf",
              ].map((doc, idx) => (
                <div
                  key={idx}
                  onClick={() => setSelectedDoc(doc)}
                  className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-xs cursor-pointer transition-all ${
                    selectedDoc === doc
                      ? "bg-slate-800 text-blue-400 font-medium border border-slate-700"
                      : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-300"
                  }`}
                >
                  <FileText className="w-3.5 h-3.5 flex-shrink-0" />
                  <span className="truncate">{doc}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Upload Box */}
        <div className="border border-dashed border-border hover:border-blue-500/50 rounded-xl p-4 text-center cursor-pointer transition-all bg-background/50">
          <UploadCloud className="w-6 h-6 text-slate-400 mx-auto mb-2" />
          <div className="text-xs font-medium text-slate-300">Upload New PDF</div>
          <div className="text-[10px] text-slate-500 mt-0.5">Auto-Indexed with GraphRAG</div>
        </div>
      </div>

      {/* 2. Main Content Canvas */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top bar */}
        <div className="h-14 border-b border-border bg-surface/50 backdrop-blur-md px-6 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="text"
                placeholder="Global hybrid search (BM25 + BGE-M3)..."
                className="bg-background border border-border rounded-lg pl-9 pr-4 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500 w-80"
              />
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2 text-xs text-slate-400">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>Inference: vLLM GPU Active</span>
            </div>
            <div className="w-8 h-8 rounded-full bg-slate-800 border border-border flex items-center justify-center text-xs font-semibold text-slate-300">
              U
            </div>
          </div>
        </div>

        {/* Dynamic Main Views */}
        <div className="flex-1 p-6 overflow-hidden">
          {activeTab === "workspace" && (
            <div className="grid grid-cols-12 gap-6 h-full">
              <div className="col-span-7 h-full">
                <DocumentViewer
                  documentTitle={selectedDoc}
                  totalPages={12}
                  activePage={activePage}
                  onPageChange={setActivePage}
                />
              </div>
              <div className="col-span-5 h-full">
                <ChatPanel />
              </div>
            </div>
          )}

          {activeTab === "graph" && (
            <div className="h-full">
              <KnowledgeGraph />
            </div>
          )}

          {activeTab === "summary" && (
            <div className="max-w-3xl mx-auto h-full overflow-y-auto space-y-6 pt-4">
              <SummaryCard
                title="DocMind Architecture & Model Verification Summary"
                summaryMarkdown="The system successfully factors long-range documents into a 4-tier memory tree. Hierarchical Landmark Memory enables low-footprint 128k context processing. Graph conditioning injects structured topology into intermediate attention blocks, guaranteeing consistent multi-hop logical reasoning."
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
