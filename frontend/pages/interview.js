import { useState, useEffect } from "react";
import { useRouter } from "next/router";
import VideoMonitor from "../components/interview/VideoMonitor";
import AlertPanel from "../components/interview/AlertPanel";
import SessionInfo from "../components/interview/SessionInfo";
import RealTimeAlerts from "../components/interview/RealTimeAlerts";

export default function Interview() {
  const router = useRouter();
  const { session, name } = router.query;
  const [sessionActive, setSessionActive] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [sessionStats, setSessionStats] = useState({
    duration: 0,
    focusLoss: 0,
    suspiciousEvents: 0,
  });

  useEffect(() => {
    if (session && name) {
      setSessionActive(true);
    }
  }, [session, name]);

  const addAlert = (alert) => {
    setAlerts((prev) => [alert, ...prev.slice(0, 9)]); // Keep last 10 alerts
  };

  const updateStats = (stats) => {
    setSessionStats((prev) => ({
      ...prev,
      ...stats,
    }));
  };

  const handleCameraError = () => {
    alert(
      "Camera access is compulsory for the interview. You will be redirected to the home page."
    );
    router.push("/");
  };

  const endSession = async () => {
    setSessionActive(false);

    try {
      const response = await fetch(
        `http://localhost:8000/api/session/${session}/report`
      );
      const report = await response.json();

      alert(
        `Interview completed!\nIntegrity Score: ${report.integrity_score}%\nTotal Events: ${report.total_events}`
      );
    } catch (error) {
      console.error("Failed to get report:", error);
    }

    router.push("/");
  };

  if (!session || !name) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-gray-900">
            Invalid Session
          </h2>
          <button
            onClick={() => router.push("/")}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            Go Home
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <RealTimeAlerts alerts={alerts} />
      <div style={{ maxWidth: "1200px", margin: "0 auto", padding: "1.5rem" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "2fr 1fr",
            gap: "1.5rem",
          }}
        >
          {/* Main Video Area */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex justify-between items-center mb-4">
              <h2
                style={{
                  fontSize: "1.25rem",
                  fontWeight: "600",
                  color: "#111827",
                }}
              >
                Interview Session - {name}
              </h2>
              <span
                className={
                  sessionActive
                    ? "bg-green-100 text-green-800"
                    : "bg-red-100 text-red-800"
                }
                style={{
                  padding: "0.25rem 0.75rem",
                  borderRadius: "9999px",
                  fontSize: "0.875rem",
                }}
              >
                {sessionActive ? "Active" : "Inactive"}
              </span>
            </div>

            <VideoMonitor
              sessionId={session}
              onAlert={addAlert}
              onStatsUpdate={updateStats}
              active={sessionActive}
              onCameraError={handleCameraError}
            />

            <div style={{ marginTop: "1rem", textAlign: "center" }}>
              <button
                onClick={endSession}
                className="px-6 py-2 bg-red-600 text-white rounded hover:bg-red-700"
              >
                End Interview
              </button>
            </div>
          </div>

          {/* Side Panel */}
          <div>
            <SessionInfo stats={sessionStats} />
            <div style={{ marginTop: "1.5rem" }}>
              <AlertPanel alerts={alerts} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
