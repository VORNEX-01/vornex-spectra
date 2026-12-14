import { isValidElement, type ReactNode } from 'react'
import ReactMarkdown, { type Components } from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeHighlight from 'rehype-highlight'
import 'highlight.js/styles/github-dark.css'

type Props={
  text:string
  copiedAction:string|null
  copyText:(value:string,key:string)=>Promise<void>
}

function nodeText(node:ReactNode):string{
  if(typeof node==='string'||typeof node==='number')return String(node)
  if(Array.isArray(node))return node.map(nodeText).join('')
  if(isValidElement<{children?:ReactNode}>(node))return nodeText(node.props.children)
  return ''
}

export default function ChatMarkdown({text,copiedAction,copyText}:Props){
  const components:Components={
    pre({children,...props}){
      const first=Array.isArray(children)?children[0]:children
      const className=isValidElement(first)?String((first.props as {className?:string}).className||''):''
      const language=className.replace(/^language-/,'')||'code'
      const raw=nodeText(children)
      const key='code-'+raw.slice(0,48)
      return <div className="markdown-code"><div className="markdown-code-head"><span>{language}</span><button type="button" onClick={()=>void copyText(raw,key)}>{copiedAction===key?'کپی شد':'کپی کد'}</button></div><pre {...props}>{children}</pre></div>
    },
    table({children,...props}){
      return <div className="markdown-table-wrap"><table {...props}>{children}</table></div>
    }
  }
  return <div className="message-text markdown-body" dir="auto"><ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeHighlight]} components={components}>{text}</ReactMarkdown></div>
}
