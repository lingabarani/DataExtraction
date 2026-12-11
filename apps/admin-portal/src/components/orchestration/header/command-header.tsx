"use client";

import { HeaderStatusResponse } from "../types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Server,
  Cpu,
  Database,
  Search,
  Send,
  RefreshCw,
  Clock,
  Activity,
  CheckCircle2,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface CommandHeaderProps {
  data: HeaderStatusResponse | null;
  isLoading: boolean;
  onRefresh: () => void;
}

export function CommandHeader({ data, isLoading, onRefresh }: CommandHeaderProps) {
  const platform = data?.platform;
  const temporal = data?.temporal ?? {
    status: "UNKNOWN",
    endpoint: "",
    active_workflows: 0,
    pending_workflows: 0,
  };
  const database = data?.database ?? {
    status: "UNKNOWN",
    master_records: 0,
    ping_ms: 0,
  };
  const opensearch = data?.opensearch ?? {
    status: "UNKNOWN",
    synced_documents: 0,
  };
  const onereach = data?.onereach ?? {
    status: "UNKNOWN",
    webhook_status: "UNKNOWN",
  };

  const activeWorkflows = data?.telemetry?.active_workflows ?? 0;
  const pendingWorkflows = data?.telemetry?.pending_workflows ?? 0;
  const lastRun = data?.telemetry?.last_successful_run;

  return (
    <div className="flex flex-col gap-4 border-b border-border/70 bg-card/40 p-4 sm:p-6 backdrop-blur">
      {/* Top operational bar */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary/10 border border-primary/25">
              <Cpu className="h-4 w-4 text-primary animate-pulse" />
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight text-foreground flex items-center gap-2">
                Temporal Orchestration Command Center
                <Badge
                  variant="outline"
                  className={cn("text-[10px] font-mono uppercase tracking-wider py-0", data ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20" : "text-muted-foreground border-border")}
                >
                  {data ? "LIVE TELEMETRY" : "TELEMETRY UNAVAILABLE"}
                </Badge>
              </h1>
              <p className="text-xs text-muted-foreground">
                Autonomous B2B data extraction, entity resolution, and certified Master Golden Record pipeline
              </p>
            </div>
          </div>
        </div>

        {/* Global Action Refresh */}
        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            size="sm"
            onClick={onRefresh}
            disabled={isLoading}
            className="h-8 gap-1.5 border-border/80 text-xs font-mono font-medium hover:bg-muted/60"
          >
            <RefreshCw
              className={cn("h-3.5 w-3.5 text-muted-foreground", isLoading && "animate-spin text-primary")}
            />
            {isLoading ? "Syncing..." : "Refresh Status"}
          </Button>
        </div>
      </div>

      {/* Cluster Health Pills */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2.5 pt-1">
        {/* Platform Status */}
        <div className="flex items-center gap-2.5 rounded-lg border border-border/60 bg-background/50 px-3 py-2 text-xs">
          <div className="relative flex h-2 w-2 items-center justify-center">
            <span className={cn("relative inline-flex h-1.5 w-1.5 rounded-full", platform?.status === "ONLINE" ? "bg-emerald-500" : "bg-muted-foreground")} />
          </div>
          <Server className="h-3.5 w-3.5 text-muted-foreground/70" />
          <div className="min-w-0 flex-1">
            <div className="text-[10px] uppercase font-semibold text-muted-foreground/60 tracking-wider">Platform</div>
            <div className="truncate font-mono font-medium text-foreground">
              {platform ? <>{platform.status} <span className="text-[10px] text-muted-foreground">({platform.latency_ms}ms)</span></> : "Unavailable"}
            </div>
          </div>
        </div>

        {/* Temporal Status */}
        <div className="flex items-center gap-2.5 rounded-lg border border-border/60 bg-background/50 px-3 py-2 text-xs">
          <div className="relative flex h-2 w-2 items-center justify-center">
            <span className={cn("relative inline-flex h-1.5 w-1.5 rounded-full", data?.temporal?.status === "DURABLE" ? "bg-emerald-500" : "bg-muted-foreground")} />
          </div>
          <Cpu className="h-3.5 w-3.5 text-muted-foreground/70" />
          <div className="min-w-0 flex-1">
            <div className="text-[10px] uppercase font-semibold text-muted-foreground/60 tracking-wider">Temporal</div>
            <div className="truncate font-mono font-medium text-foreground">
              {data ? temporal.status : "Unavailable"}
            </div>
          </div>
        </div>

        {/* Database Status */}
        <div className="flex items-center gap-2.5 rounded-lg border border-border/60 bg-background/50 px-3 py-2 text-xs">
          <div className={cn("h-1.5 w-1.5 rounded-full", data?.database?.status === "CONNECTED" ? "bg-emerald-500" : "bg-muted-foreground")} />
          <Database className="h-3.5 w-3.5 text-muted-foreground/70" />
          <div className="min-w-0 flex-1">
            <div className="text-[10px] uppercase font-semibold text-muted-foreground/60 tracking-wider">Database</div>
            <div className="truncate font-mono font-medium text-foreground">
              {data ? <>{database.master_records.toLocaleString()} <span className="text-[10px] text-muted-foreground">Master</span></> : "Unavailable"}
            </div>
          </div>
        </div>

        {/* OpenSearch Status */}
        <div className="flex items-center gap-2.5 rounded-lg border border-border/60 bg-background/50 px-3 py-2 text-xs">
          <div className={cn("h-1.5 w-1.5 rounded-full", data?.opensearch?.status === "SYNCED" ? "bg-emerald-500" : "bg-muted-foreground")} />
          <Search className="h-3.5 w-3.5 text-muted-foreground/70" />
          <div className="min-w-0 flex-1">
            <div className="text-[10px] uppercase font-semibold text-muted-foreground/60 tracking-wider">OpenSearch</div>
            <div className="truncate font-mono font-medium text-foreground">
              {data ? opensearch.status : "Unavailable"}
            </div>
          </div>
        </div>

        {/* OneReach Status */}
        <div className="col-span-2 sm:col-span-1 flex items-center gap-2.5 rounded-lg border border-border/60 bg-background/50 px-3 py-2 text-xs">
          <div className={cn("h-1.5 w-1.5 rounded-full", data?.onereach?.status === "ACTIVE" ? "bg-emerald-500" : "bg-muted-foreground")} />
          <Send className="h-3.5 w-3.5 text-muted-foreground/70" />
          <div className="min-w-0 flex-1">
            <div className="text-[10px] uppercase font-semibold text-muted-foreground/60 tracking-wider">OneReach</div>
            <div className="truncate font-mono font-medium text-foreground">
              {data ? onereach.status : "Unavailable"}
            </div>
          </div>
        </div>
      </div>

      {/* Primary KPI Header Ribbon */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
        <div className="flex items-center justify-between rounded-lg border border-border/70 bg-card p-3 shadow-xs">
          <div className="space-y-0.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground/70">
              Active Workflows
            </p>
            <p className="text-2xl font-bold font-mono tracking-tight text-foreground">
              {data ? activeWorkflows : "—"}
            </p>
          </div>
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-blue-500/10 text-blue-500">
            <Activity className="h-5 w-5" />
          </div>
        </div>

        <div className="flex items-center justify-between rounded-lg border border-border/70 bg-card p-3 shadow-xs">
          <div className="space-y-0.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground/70">
              Pending Workflows
            </p>
            <p className="text-2xl font-bold font-mono tracking-tight text-foreground">
              {data ? pendingWorkflows : "—"}
            </p>
          </div>
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-amber-500/10 text-amber-500">
            <Clock className="h-5 w-5" />
          </div>
        </div>

        <div className="flex items-center justify-between rounded-lg border border-border/70 bg-card p-3 shadow-xs">
          <div className="space-y-0.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground/70">
              Last Successful Run
            </p>
            <p className="text-sm font-semibold font-mono tracking-tight text-foreground truncate max-w-[200px]">
              {lastRun ? `${lastRun.duration_seconds.toFixed(1)}s elapsed` : "Unavailable"}
            </p>
            <p className="text-[10px] font-mono text-muted-foreground/60" suppressHydrationWarning>
              {lastRun?.completed_at ? new Date(lastRun.completed_at).toLocaleTimeString() : "No verified run reported"}
            </p>
          </div>
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-emerald-500/10 text-emerald-500">
            <CheckCircle2 className="h-5 w-5" />
          </div>
        </div>
      </div>
    </div>
  );
}

