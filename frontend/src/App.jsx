import { useState, useEffect, useRef } from "react";
import axios from "axios";
import { Send, Bot, Plus } from "lucide-react";
import Message from "./components/Message";
import "./App.css";


function App() {

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const bottomRef = useRef(null);


  useEffect(() => {

    bottomRef.current?.scrollIntoView({
      behavior:"smooth"
    });

  }, [messages, loading]);




  async function askQuestion(customQuestion) {

    const query = customQuestion || question;

    if(!query.trim()) return;


    setMessages(prev => [
      ...prev,
      {
        role:"user",
        text:query
      }
    ]);


    setQuestion("");
    setLoading(true);



    try {

      const response = await axios.post(
        "http://127.0.0.1:8000/ask",
        {
          question:query
        }
      );


      setMessages(prev => [
        ...prev,
        {
          role:"bot",
          text:response.data.answer,
          severity:response.data.severity,
          commands:response.data.commands,
          sources:response.data.sources
        }
      ]);


    }


    catch(error){

      setMessages(prev => [
        ...prev,
        {
          role:"bot",
          text:
          "❌ Unable to connect to KubeGPT backend. Please check FastAPI and Ollama are running.",
          severity:"warning",
          commands:[],
          sources:[]
        }
      ]);

    }


    setLoading(false);

  }





  function newChat(){

    if(messages.length){

      setHistory(prev=>[
        ...prev,
        messages[0].text
      ]);

    }

    setMessages([]);

  }





return (

<div className="layout">



<div className="sidebar">


<div className="brand">


<div className="brand-logo">
✦
</div>



<div className="brand-text">

<h1>
KubeGPT
</h1>


<span>
AI Cluster Brain
</span>


</div>


</div>





<button
className="new-chat"
onClick={newChat}
>

<Plus size={18}/>

New Chat

</button>





<h3>
History
</h3>


{
history.map((item,index)=>(

<div
className="history-item"
key={index}
>

{item.slice(0,35)}

</div>

))
}





<h3>
Quick Diagnostics
</h3>


<button
className="suggestion"
onClick={()=>askQuestion("What is CrashLoopBackOff?")}
>
🔥 CrashLoopBackOff
</button>


<button
className="suggestion"
onClick={()=>askQuestion("What is ImagePullBackOff?")}
>
📦 ImagePullBackOff
</button>


<button
className="suggestion"
onClick={()=>askQuestion("Explain Kubernetes liveness and readiness probes")}
>
❤️ Health Probes
</button>


<button
className="suggestion"
onClick={()=>askQuestion("How to debug Kubernetes pods?")}
>
⚙ Pod Debugging
</button>


</div>






<div className="app">



<div className="header">


<Bot size={30}/>


<div>

<h1>
Kubernetes Assistant
</h1>


<p>
AI powered cluster troubleshooting
</p>


</div>


</div>






<div className="chat">



{
messages.length===0 &&

<div className="welcome">


<div className="logo-glow">

✦

</div>



<h1>
KubeGPT
</h1>


<h2>
AI-powered Kubernetes Troubleshooting Assistant
</h2>



<p>
Ask about pods, deployments, services,
networking, or cluster failures.

</p>


<div className="cards">


<button
onClick={()=>askQuestion("What is CrashLoopBackOff?")}
>
🔥 CrashLoopBackOff
</button>


<button
onClick={()=>askQuestion("What is ImagePullBackOff?")}
>
📦 ImagePullBackOff
</button>


<button
onClick={()=>askQuestion("Explain Kubernetes Pods")}
>
🚀 Pods
</button>


<button
onClick={()=>askQuestion("Explain Kubernetes Deployments")}
>
📋 Deployments
</button>


<button
onClick={()=>askQuestion("Explain Kubernetes Services")}
>
🌐 Services
</button>


<button
onClick={()=>askQuestion("How to debug Kubernetes pods?")}
>
🛠 Debug Pods
</button>


</div>


</div>

}




{
messages.map((message,index)=>(

<Message
key={index}
message={message}
/>

))
}




{
loading &&

<div className="typing">

✦ KubeGPT is analyzing...

</div>

}




<div ref={bottomRef}/>


</div>







<div className="input-area">


<input

value={question}

placeholder="Ask Kubernetes question..."

onChange={(e)=>setQuestion(e.target.value)}

onKeyDown={(e)=>{

if(e.key==="Enter")
askQuestion();

}}

/>



<button
onClick={()=>askQuestion()}
>

<Send size={22}/>

</button>


</div>




</div>


</div>


);


}


export default App;