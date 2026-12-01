export default function HeartbeatPulse() {
  return (
    <div className="inline-flex items-center space-x-1 text-emerald-500">
      <span className="h-2 w-2 rounded-full bg-emerald-500 animate-ping" />
      <span className="h-2 w-2 rounded-full bg-emerald-500" />
    </div>
  );
}
