import React, { useState } from "react";
import axios from "axios";

function App() {

  const [image, setImage] = useState(null);
  const [detections, setDetections] = useState([]);

  const handleUpload = (event) => {
    setImage(event.target.files[0]);
  };

  const handleDetect = async () => {

    const formData = new FormData();

    formData.append("file", image);

    const response = await axios.post(
      "http://localhost:5000/detect",
      formData
    );

    setDetections(response.data);
  };

  return (
    <div style={{ padding: 20 }}>

      <h1>
        Vision Companion – Object Detection
      </h1>

      <input
        type="file"
        onChange={handleUpload}
      />

      <button onClick={handleDetect}>
        Detect Objects
      </button>

      <h2>Detections:</h2>

      {detections.map((d, index) => (

        <div key={index}>

          <p>
            {d.class}
          </p>

          <p>
            Confidence: {d.confidence}
          </p>

        </div>

      ))}

    </div>
  );
}

export default App;
