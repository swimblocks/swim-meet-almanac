// Structured logs: one JSON object per line on standard output.
export function log(event: string, fields: Record<string, unknown> = {}): void {
  const { severity = "INFO", ...rest } = fields;
  console.log(JSON.stringify({ severity, event, time: new Date().toISOString(), ...rest }));
}
