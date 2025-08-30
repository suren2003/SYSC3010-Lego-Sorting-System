// This component fetches and displays recent logs from the backend.
// Logs are updated every 3 seconds using polling to provide real-time updates.

import React, { useEffect, useState } from "react";

/**
 * Logs Component
 *
 * This component fetches and displays recent logs from the backend.
 * Logs are updated every 3 seconds using polling.
 */
const Logs = () => {
  const [logs, setLogs] = useState([]); // State to store logs

  const POLLING_INTERVAL_MS = 3000;
  /**
   * Fetch logs from the backend.
   *
   * Makes a GET request to the backend to retrieve the logs and updates the state.
   * Logs an error to the console if the fetch fails.
   */
  const fetchLogs = () => {
    fetch("http://127.0.0.1:5000/logs")
      .then((res) => res.json())
      .then((data) => setLogs(data)) // Update the logs state with the fetched data
      .catch((error) => console.error("Error fetching logs:", error)); // Log any errors
  };

  useEffect(() => {
    fetchLogs(); // Perform an initial fetch of logs when the component mounts
    const interval = setInterval(fetchLogs, POLLING_INTERVAL_MS); // Will poll the logs at the specified interval

    // Cleanup the interval when the component unmounts
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="logs-container">
      <h2 className="logs-title">Recent Logs</h2>
      <div className="logs-content">
        <ul>
          {logs.map((log) => (
            <li key={log.id}>
              {/* Format the log time to a readable string and display the log message */}
              {new Date(log.time).toLocaleString()} - {log.log}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default Logs;
