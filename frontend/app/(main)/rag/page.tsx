"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Loader2, Upload, Search, FileText } from "lucide-react";
import { uploadFile, searchDocuments, ragQuery, getRAGStats } from "@/lib/api/rag";

export default function RAGPage() {
  const [tab, setTab] = useState<"upload" | "search">("upload");
  const [stats, setStats] = useState({ total_chunks: 0, total_documents: 0 });
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [ragQuestion, setRagQuestion] = useState("");
  const [ragAnswer, setRagAnswer] = useState("");
  const [isSearching, setIsSearching] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isAsking, setIsAsking] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadStats = useCallback(async () => {
    try {
      const s = await getRAGStats();
      setStats(s);
    } catch {}
  }, []);

  useEffect(() => { loadStats(); }, [loadStats]);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setIsUploading(true);
    try {
      await uploadFile(file);
      await loadStats();
    } catch (err) {
      console.error(err);
    }
    setIsUploading(false);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setIsSearching(true);
    try {
      const res = await searchDocuments(searchQuery);
      setSearchResults(res.results);
    } catch (err) {
      console.error(err);
    }
    setIsSearching(false);
  };

  const handleRagQuery = async () => {
    if (!ragQuestion.trim()) return;
    setIsAsking(true);
    setRagAnswer("");
    try {
      await ragQuery(
        ragQuestion,
        (event, data) => {
          if (event === "delta") setRagAnswer((prev) => prev + data.content);
          else if (event === "message_stop") setIsAsking(false);
        },
        (err) => { console.error(err); setIsAsking(false); }
      );
    } catch (err) {
      console.error(err);
      setIsAsking(false);
    }
  };

  return (
    <div className="h-full overflow-y-auto p-4 md:p-8">
      <div className="max-w-4xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold">知识库 (RAG)</h1>
          <p className="text-muted-foreground">
            已索引 {stats.total_chunks} chunks · {stats.total_documents} 个文档
          </p>
        </div>

        {/* Tabs */}
        <div className="flex gap-2">
          <Button variant={tab === "upload" ? "default" : "outline"} onClick={() => setTab("upload")}>
            <Upload className="mr-2 h-4 w-4" /> 上传文档
          </Button>
          <Button variant={tab === "search" ? "default" : "outline"} onClick={() => setTab("search")}>
            <Search className="mr-2 h-4 w-4" /> 检索 & QA
          </Button>
        </div>

        {tab === "upload" && (
          <Card>
            <CardHeader>
              <CardTitle>文档摄入</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="border-2 border-dashed rounded-lg p-8 text-center">
                <FileText className="mx-auto h-8 w-8 text-muted-foreground mb-2" />
                <p className="text-sm text-muted-foreground mb-4">支持 PDF、TXT、MD 文件</p>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.txt,.md"
                  onChange={handleUpload}
                  className="hidden"
                />
                <Button onClick={() => fileInputRef.current?.click()} disabled={isUploading}>
                  {isUploading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Upload className="mr-2 h-4 w-4" />}
                  {isUploading ? "摄入中..." : "选择文件"}
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {tab === "search" && (
          <div className="space-y-6">
            {/* Semantic Search */}
            <Card>
              <CardHeader>
                <CardTitle>语义搜索</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex gap-2">
                  <Input
                    placeholder="输入搜索关键词..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                  />
                  <Button onClick={handleSearch} disabled={isSearching}>
                    {isSearching ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
                  </Button>
                </div>
                {searchResults.map((r, i) => (
                  <div key={i} className="p-3 bg-muted/50 rounded-md">
                    <p className="text-sm">{r.content}</p>
                    <span className="text-xs text-muted-foreground">相关度: {r.score}</span>
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* RAG QA */}
            <Card>
              <CardHeader>
                <CardTitle>RAG 问答</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex gap-2">
                  <Input
                    placeholder="基于知识库提问..."
                    value={ragQuestion}
                    onChange={(e) => setRagQuestion(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && handleRagQuery()}
                  />
                  <Button onClick={handleRagQuery} disabled={isAsking}>
                    {isAsking ? <Loader2 className="h-4 w-4 animate-spin" /> : "提问"}
                  </Button>
                </div>
                {ragAnswer && (
                  <div className="p-4 bg-muted/50 rounded-md">
                    <p className="text-sm whitespace-pre-wrap">{ragAnswer}</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
}
