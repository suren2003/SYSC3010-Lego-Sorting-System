// This is the main application component for the LEGO Sorting Machine GUI.
// It combines various components, such as Title, Stats, Logs, and BinConfig,
// to create the user interface for managing and monitoring the sorting system.

import React from "react";
import Title from "./components/Title";
import Stats from "./components/Stats";
import Logs from "./components/Logs";
import BinConfig from "./components/BinConfig";
import "./App.css";

const App = () => {
  return (
    <div className="container">
      <Title />
      <div className="content">
        <div className="left-column">
          <Stats />
          <Logs />
        </div>
        <div className="right-column">
          <BinConfig />
        </div>
      </div>
    </div>
  );
};

export default App;
