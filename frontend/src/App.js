import { useState } from "react";
import ProjectSelector from "./Components/ProjectSelector";
import Chat from "./Components/Chat";

function App() {
  const [project, setProject] = useState("");

  return (
    <>
      {!project ? (
        <ProjectSelector setProject={setProject} />
      ) : (
        <Chat project={project} setProject={setProject} />
      )}
    </>
  );
}

export default App;