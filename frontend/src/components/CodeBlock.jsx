import { Copy } from "lucide-react";
import { useState } from "react";


function CodeBlock({code}){


const [copied,setCopied] = useState(false);



async function copy(){

await navigator.clipboard.writeText(code);

setCopied(true);


setTimeout(()=>{

setCopied(false);

},2000);


}




return (

<div className="code-card">


<div className="code-header">


<span>
Kubernetes Command
</span>


<button onClick={copy}>

<Copy size={15}/>

{
copied
?
"Copied"
:
"Copy"
}

</button>


</div>



<pre>

{code}

</pre>



</div>


);


}


export default CodeBlock;