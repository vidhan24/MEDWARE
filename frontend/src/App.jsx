import React from "react";

function App() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-900 text-white">
      <h1 className="text-6xl font-bold text-red-500 mb-6">
        🚀 Tailwind is Working!
      </h1>
      <p className="text-lg text-green-400">
        If this text is green and the background is dark, Tailwind is active ✅
      </p>
      <button className="mt-6 px-6 py-3 bg-blue-600 hover:bg-blue-800 text-white rounded-xl shadow-lg">
        Test Button
      </button>
    </div>
  );
}

export default App;
