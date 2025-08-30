// This component fetches inventory data from the backend and displays it as a bar chart.
// The chart updates every 3 seconds to reflect the current state of the inventory.

import React, { useEffect, useState, useRef } from "react";
import Chart from "chart.js/auto";

/**
 * Stats Component
 *
 * This component fetches inventory data from the backend and displays it as a bar chart.
 * The chart updates every 3 seconds using polling.
 */
const Stats = () => {
  const [inventory, setInventory] = useState([]); // State to store inventory data
  const chartRef = useRef(null); // Reference for the canvas element
  const chartInstanceRef = useRef(null); // Reference for the chart instance

  const POLLING_INTERVAL_MS = 3000;

  /**
   * Fetch inventory data from the backend.
   *
   * Makes a GET request to the backend to retrieve inventory data and updates the state.
   * Logs an error to the console if the fetch fails.
   */
  const fetchInventory = () => {
    fetch("http://127.0.0.1:5000/inventory")
      .then((res) => res.json())
      .then((data) => setInventory(data)) // Update the inventory state with the fetched data
      .catch((error) => console.error("Error fetching inventory:", error)); // Log any errors
  };

  useEffect(() => {
    fetchInventory(); // Perform an initial fetch of inventory data when the component mounts
    const interval = setInterval(fetchInventory, POLLING_INTERVAL_MS); // Will poll the logs at the specified interval

    // Cleanup interval on component unmount
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (inventory.length > 0) {
      const ctx = chartRef.current.getContext("2d"); // Get the canvas context

      // Destroy the previous chart instance if it exists (previous existing chart instance causes error)
      if (chartInstanceRef.current) {
        chartInstanceRef.current.destroy();
      }

      /**
       * Get the background color for a bar based on the label.
       *
       * @param {string} label - The label of the bar (e.g., bin content).
       * @returns {string} The background color for the bar.
       */
      const getBackgroundColor = (label) => {
        const colors = [
          "red",
          "blue",
          "green",
          "yellow",
          "orange",
          "purple",
          "pink",
        ];
        return colors.includes(label.toLowerCase())
          ? label.toLowerCase()
          : "black";
      };

      // Create a new chart and store the instance in the ref
      chartInstanceRef.current = new Chart(ctx, {
        type: "bar",
        data: {
          labels: inventory.map((item) => item.content), // Bin labels (e.g., red, blue)
          datasets: [
            {
              data: inventory.map((item) => item.count), // Bin counts
              backgroundColor: inventory.map((item) =>
                getBackgroundColor(item.content)
              ), // Bar colors
            },
          ],
        },
        options: {
          responsive: true,
          animation: false, // Disable animation for real-time updates
          scales: {
            y: {
              beginAtZero: true, // Start y-axis from 0
              ticks: {
                callback: function (value) {
                  return value; // Return the raw value of the item count
                },
              },
              title: {
                display: true,
                text: "Item Count", // Label for the y-axis
              },
            },
            x: {
              title: {
                display: true,
                text: "Bins", // Label for the x-axis (content)
              },
            },
          },
          plugins: {
            legend: {
              display: false, // Hide the legend if it's not needed
            },
          },
        },
      });
    }

    // Cleanup function to destroy the chart when the component unmounts
    return () => {
      if (chartInstanceRef.current) {
        chartInstanceRef.current.destroy();
      }
    };
  }, [inventory]);

  return (
    <div className="stats">
      <h2>Piece Count per Bin</h2>
      <canvas ref={chartRef} id="inventoryChart"></canvas>
    </div>
  );
};

export default Stats;
