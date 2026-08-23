import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DocMind | AI Document Intelligence Workspace",
  description: "Enterprise Proprietary Document Intelligence, GraphRAG, and Evidence Grounding",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-background text-slate-100 min-h-screen antialiased">
        {children}
      </body>
    </html>
  );
}
