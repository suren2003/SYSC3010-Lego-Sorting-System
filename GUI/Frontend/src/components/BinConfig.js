// This component allows users to configure the bins for sorting LEGO pieces.
// Users can select bin colors, set sorting styles, and define limits per bin.
// It also provides controls to start, stop, and reset the sorting system.

import React, { useState, useEffect } from "react";

let options = ["red", "blue", "green", "yellow", "orange", "purple", "misc"];

/**
 * BinConfig Component
 *
 * This component allows users to configure the bins for sorting LEGO pieces.
 * Users can select bin colors, set sorting styles, and define limits per bin.
 * It also provides controls to start, stop, and reset the system.
 */
const BinConfig = () => {
  const [selectedOptions, setSelectedOptions] = useState(Array(4).fill(""));
  const [sortingStyle, setSortingStyle] = useState("Colour");
  const [limitPerBin, setLimitPerBin] = useState("100");
  const [systemStatus, setSystemStatus] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [isStopping, setIsStopping] = useState(false);

  useEffect(() => {
    // Fetch the initial system status from the server
    fetch("/system-status")
      .then((response) => response.json())
      .then((data) => setSystemStatus(data.status));
  }, []);

  /**
   * Handles changes to the bin selection dropdowns.
   *
   * @param {number} index - The index of the bin being updated.
   * @param {string} value - The selected value for the bin.
   */
  const handleSelectChange = (index, value) => {
    const newSelectedOptions = [...selectedOptions];
    newSelectedOptions[index] = value;
    setSelectedOptions(newSelectedOptions);
  };

  /**
   * Filters available options for a specific bin to avoid duplicate selections.
   *
   * @param {number} index - The index of the bin being checked.
   * @returns {Array<string>} An array of available options for the bin.
   */
  const getAvailableOptions = (index) => {
    return options.filter(
      (option) =>
        !selectedOptions.includes(option) || selectedOptions[index] === option
    );
  };

  /**
   * Handles the form submission to start or update the system.
   * Sends the selected configuration to the backend.
   *
   * @param {Event} e - The form submission event.
   */
  const handleSubmit = (e) => {
    e.preventDefault();
    setIsLoading(true); // Set loading state to true
    const formData = {
      selectedOptions,
      sortingStyle,
      limitPerBin,
      systemStatus: 1, // Set systemStatus to 1 when start or update is pressed
    };
    fetch("/start-pressed", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(formData),
    }).then(() => {
      setSystemStatus(1); // Set systemStatus to 1 after the request is successful
      setIsLoading(false); // Set loading state to false
    });
  };

  /**
   * Handles the stop button click to stop the system.
   * Sends a stop request to the backend.
   *
   * @param {Event} e - The button click event.
   */
  const handleStop = (e) => {
    e.preventDefault();
    setIsStopping(true); // Set stopping state to true
    setIsLoading(true); // Disable start/update button as well
    const formData = {
      selectedOptions,
      sortingStyle,
      limitPerBin,
      systemStatus: 0, // Set systemStatus to 0 when stop is pressed
    };
    fetch("/stop-pressed", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(formData),
    }).then(() => {
      setSystemStatus(0); // Set systemStatus to 0 after the request is successful
      setIsStopping(false); // Set stopping state to false
      setIsLoading(false); // Enable start/update button
    });
  };

  /**
   * Handles the reset button click to reset the system.
   * Sends a reset request to the backend.
   */
  const handleReset = () => {
    fetch("/reset-pressed", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    });
  };

  /**
   * Checks if the form is valid (all bins have a selected option).
   *
   * @returns {boolean} True if the form is valid, false otherwise.
   */
  const isFormValid = selectedOptions.every((option) => option !== "");

  /**
   * Gets the CSS class name for a bin slot based on its selected color.
   *
   * @param {number} index - The index of the bin.
   * @returns {string} The CSS class name for the bin slot.
   */
  const getBinClassName = (index) => {
    const color = selectedOptions[index];
    return color ? `bin-slot ${color}` : "bin-slot";
  };

  return (
    <div className="bin-config">
      <h2>Bin Configuration</h2>
      <div className="bin-config-container">
        <div className="lazy-susan">
          {[...Array(4)].map((_, i) => (
            <div key={i} className={getBinClassName(i)}>
              <span className="bin-label">{i + 1}</span>
            </div>
          ))}
        </div>
        <form className="bin-dropdowns" onSubmit={handleSubmit}>
          {[...Array(4)].map((_, i) => (
            <label key={i}>
              Bin {i + 1}:
              <select
                value={selectedOptions[i]}
                onChange={(e) => handleSelectChange(i, e.target.value)}
              >
                <option value="">Select an option</option>
                {getAvailableOptions(i).map((element, index) => (
                  <option key={index} value={element}>
                    {element}
                  </option>
                ))}
              </select>
            </label>
          ))}
          <div className="additional-inputs">
            <label>
              Sorting Style:
              <select
                value={sortingStyle}
                onChange={(e) => setSortingStyle(e.target.value)}
              >
                <option>Colour</option>
              </select>
            </label>
            <label>
              Limit Per Bin:
              <input
                type="text"
                value={limitPerBin}
                onChange={(e) => setLimitPerBin(e.target.value)}
              />
            </label>
          </div>
          <button
            type="submit"
            disabled={!isFormValid || isLoading || isStopping}
          >
            {isLoading ? "Loading..." : systemStatus === 0 ? "Start" : "Update"}
          </button>
        </form>
        <div className="controls">
          <button className="reset" onClick={handleReset}>
            Reset Count and Logs
          </button>
          <button
            className="stop"
            disabled={systemStatus === 0 || isStopping || isLoading}
            onClick={handleStop}
          >
            {isStopping ? "Stopping..." : "Stop System"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default BinConfig;
