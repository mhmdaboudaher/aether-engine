export interface Trace {
  id: string;
  agentName: string;
  status?: string;
  latency?: number;
  timestamp?: string;
}