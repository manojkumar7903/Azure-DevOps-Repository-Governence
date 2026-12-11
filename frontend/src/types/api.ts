export interface Repository { id: string; name: string; project_id: string; project_name: string; default_branch?: string; is_disabled: boolean; web_url?: string; updated_at?: string }
export interface Finding { id: number; assessment_id?: number; repository_id?: string; repository_name?: string; rule_id: string; rule_name?: string; status?: string; severity: 'critical'|'high'|'medium'|'low'; title: string; description: string; recommendation: string }
export interface Assessment { id: number; repository_id: string; score: number; grade: string; status: string; assessed_at: string; policy_count: number; findings?: Finding[] }
export interface Overview { repository_count: number; assessed_count: number; average_score: number; finding_count: number; compliance: Record<string, number> }
export interface Settings { app_name: string; organization: string; storage: string; mode: string; identity_provider: string; integration_timeout_seconds: number }
