import { Bot, User } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import CodeBlock from "./CodeBlock";
import SourceCard from "./SourceCard";
import StatusBadge from "./StatusBadge";


function Message({ message }) {


  return (

    <div
      className={
        message.role === "user"
          ? "message-row user-row"
          : "message-row"
      }
    >


      <div className="avatar">

        {
          message.role === "user"
            ?
            <User size={18} />
            :
            <Bot size={18} />
        }

      </div>




      <div
        className={
          message.role === "user"
            ? "bubble user"
            : "bubble bot"
        }
      >


        {
          message.role === "bot" &&

          <div className="response-header">

            ✦ KubeGPT

          </div>

        }




        {
          message.role === "bot" &&
          message.severity &&

          <StatusBadge
            severity={message.severity}
          />

        }




        <div className="message-text">


          {
            message.role === "bot"

              ?

              <ReactMarkdown

                remarkPlugins={[remarkGfm]}

                components={{

                  code({ inline, children }) {


                    if (inline) {

                      return (

                        <code className="inline-code">

                          {children}

                        </code>

                      );

                    }


                    return (

                      <CodeBlock

                        code={
                          String(children)
                            .replace(/\n$/, "")
                        }

                      />

                    );

                  }

                }}

              >

                {message.text}

              </ReactMarkdown>


              :

              message.text

          }


        </div>




{
message.commands &&
message.commands.length > 0 &&

<div className="commands-section">

<h3>
🛠 Recommended Commands
</h3>


{
message.commands.map((cmd,index)=>(

<CodeBlock
key={index}
code={cmd}
/>

))

}

</div>

}
        {
          message.sources &&

          <SourceCard
            sources={message.sources}
          />

        }



      </div>


    </div>

  );


}


export default Message;