var ur=Object.defineProperty;var pr=(e,n,t)=>n in e?ur(e,n,{enumerable:!0,configurable:!0,writable:!0,value:t}):e[n]=t;var P=(e,n,t)=>pr(e,typeof n!="symbol"?n+"":n,t);var Ue=globalThis,Be=Ue.ShadowRoot&&(Ue.ShadyCSS===void 0||Ue.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,ft=Symbol(),bn=new WeakMap,xe=class{constructor(n,t,i){if(this._$cssResult$=!0,i!==ft)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=n,this.t=t}get styleSheet(){let n=this.o,t=this.t;if(Be&&n===void 0){let i=t!==void 0&&t.length===1;i&&(n=bn.get(t)),n===void 0&&((this.o=n=new CSSStyleSheet).replaceSync(this.cssText),i&&bn.set(t,n))}return n}toString(){return this.cssText}},xn=e=>new xe(typeof e=="string"?e:e+"",void 0,ft),R=(e,...n)=>{let t=e.length===1?e[0]:n.reduce((i,r,s)=>i+(o=>{if(o._$cssResult$===!0)return o.cssText;if(typeof o=="number")return o;throw Error("Value passed to 'css' function must be a 'css' function result: "+o+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(r)+e[s+1],e[0]);return new xe(t,e,ft)},vn=(e,n)=>{if(Be)e.adoptedStyleSheets=n.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let t of n){let i=document.createElement("style"),r=Ue.litNonce;r!==void 0&&i.setAttribute("nonce",r),i.textContent=t.cssText,e.appendChild(i)}},mt=Be?e=>e:e=>e instanceof CSSStyleSheet?(n=>{let t="";for(let i of n.cssRules)t+=i.cssText;return xn(t)})(e):e;var{is:hr,defineProperty:fr,getOwnPropertyDescriptor:mr,getOwnPropertyNames:gr,getOwnPropertySymbols:_r,getPrototypeOf:yr}=Object,He=globalThis,wn=He.trustedTypes,br=wn?wn.emptyScript:"",xr=He.reactiveElementPolyfillSupport,ve=(e,n)=>e,gt={toAttribute(e,n){switch(n){case Boolean:e=e?br:null;break;case Object:case Array:e=e==null?e:JSON.stringify(e)}return e},fromAttribute(e,n){let t=e;switch(n){case Boolean:t=e!==null;break;case Number:t=e===null?null:Number(e);break;case Object:case Array:try{t=JSON.parse(e)}catch{t=null}}return t}},An=(e,n)=>!hr(e,n),Sn={attribute:!0,type:String,converter:gt,reflect:!1,useDefault:!1,hasChanged:An};Symbol.metadata??=Symbol("metadata"),He.litPropertyMetadata??=new WeakMap;var U=class extends HTMLElement{static addInitializer(n){this._$Ei(),(this.l??=[]).push(n)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(n,t=Sn){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(n)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(n,t),!t.noAccessor){let i=Symbol(),r=this.getPropertyDescriptor(n,i,t);r!==void 0&&fr(this.prototype,n,r)}}static getPropertyDescriptor(n,t,i){let{get:r,set:s}=mr(this.prototype,n)??{get(){return this[t]},set(o){this[t]=o}};return{get:r,set(o){let a=r?.call(this);s?.call(this,o),this.requestUpdate(n,a,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(n){return this.elementProperties.get(n)??Sn}static _$Ei(){if(this.hasOwnProperty(ve("elementProperties")))return;let n=yr(this);n.finalize(),n.l!==void 0&&(this.l=[...n.l]),this.elementProperties=new Map(n.elementProperties)}static finalize(){if(this.hasOwnProperty(ve("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(ve("properties"))){let t=this.properties,i=[...gr(t),..._r(t)];for(let r of i)this.createProperty(r,t[r])}let n=this[Symbol.metadata];if(n!==null){let t=litPropertyMetadata.get(n);if(t!==void 0)for(let[i,r]of t)this.elementProperties.set(i,r)}this._$Eh=new Map;for(let[t,i]of this.elementProperties){let r=this._$Eu(t,i);r!==void 0&&this._$Eh.set(r,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(n){let t=[];if(Array.isArray(n)){let i=new Set(n.flat(1/0).reverse());for(let r of i)t.unshift(mt(r))}else n!==void 0&&t.push(mt(n));return t}static _$Eu(n,t){let i=t.attribute;return i===!1?void 0:typeof i=="string"?i:typeof n=="string"?n.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(n=>this.enableUpdating=n),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(n=>n(this))}addController(n){(this._$EO??=new Set).add(n),this.renderRoot!==void 0&&this.isConnected&&n.hostConnected?.()}removeController(n){this._$EO?.delete(n)}_$E_(){let n=new Map,t=this.constructor.elementProperties;for(let i of t.keys())this.hasOwnProperty(i)&&(n.set(i,this[i]),delete this[i]);n.size>0&&(this._$Ep=n)}createRenderRoot(){let n=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return vn(n,this.constructor.elementStyles),n}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(n=>n.hostConnected?.())}enableUpdating(n){}disconnectedCallback(){this._$EO?.forEach(n=>n.hostDisconnected?.())}attributeChangedCallback(n,t,i){this._$AK(n,i)}_$ET(n,t){let i=this.constructor.elementProperties.get(n),r=this.constructor._$Eu(n,i);if(r!==void 0&&i.reflect===!0){let s=(i.converter?.toAttribute!==void 0?i.converter:gt).toAttribute(t,i.type);this._$Em=n,s==null?this.removeAttribute(r):this.setAttribute(r,s),this._$Em=null}}_$AK(n,t){let i=this.constructor,r=i._$Eh.get(n);if(r!==void 0&&this._$Em!==r){let s=i.getPropertyOptions(r),o=typeof s.converter=="function"?{fromAttribute:s.converter}:s.converter?.fromAttribute!==void 0?s.converter:gt;this._$Em=r;let a=o.fromAttribute(t,s.type);this[r]=a??this._$Ej?.get(r)??a,this._$Em=null}}requestUpdate(n,t,i,r=!1,s){if(n!==void 0){let o=this.constructor;if(r===!1&&(s=this[n]),i??=o.getPropertyOptions(n),!((i.hasChanged??An)(s,t)||i.useDefault&&i.reflect&&s===this._$Ej?.get(n)&&!this.hasAttribute(o._$Eu(n,i))))return;this.C(n,t,i)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(n,t,{useDefault:i,reflect:r,wrapped:s},o){i&&!(this._$Ej??=new Map).has(n)&&(this._$Ej.set(n,o??t??this[n]),s!==!0||o!==void 0)||(this._$AL.has(n)||(this.hasUpdated||i||(t=void 0),this._$AL.set(n,t)),r===!0&&this._$Em!==n&&(this._$Eq??=new Set).add(n))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let n=this.scheduleUpdate();return n!=null&&await n,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[r,s]of this._$Ep)this[r]=s;this._$Ep=void 0}let i=this.constructor.elementProperties;if(i.size>0)for(let[r,s]of i){let{wrapped:o}=s,a=this[r];o!==!0||this._$AL.has(r)||a===void 0||this.C(r,void 0,s,a)}}let n=!1,t=this._$AL;try{n=this.shouldUpdate(t),n?(this.willUpdate(t),this._$EO?.forEach(i=>i.hostUpdate?.()),this.update(t)):this._$EM()}catch(i){throw n=!1,this._$EM(),i}n&&this._$AE(t)}willUpdate(n){}_$AE(n){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(n)),this.updated(n)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(n){return!0}update(n){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(n){}firstUpdated(n){}};U.elementStyles=[],U.shadowRootOptions={mode:"open"},U[ve("elementProperties")]=new Map,U[ve("finalized")]=new Map,xr?.({ReactiveElement:U}),(He.reactiveElementVersions??=[]).push("2.1.2");var St=globalThis,$n=e=>e,Ke=St.trustedTypes,kn=Ke?Ke.createPolicy("lit-html",{createHTML:e=>e}):void 0,Ln="$lit$",K=`lit$${Math.random().toFixed(9).slice(2)}$`,On="?"+K,vr=`<${On}>`,V=document,Se=()=>V.createComment(""),Ae=e=>e===null||typeof e!="object"&&typeof e!="function",At=Array.isArray,wr=e=>At(e)||typeof e?.[Symbol.iterator]=="function",_t=`[ 	
\f\r]`,we=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,En=/-->/g,Tn=/>/g,Y=RegExp(`>|${_t}(?:([^\\s"'>=/]+)(${_t}*=${_t}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),In=/'/g,Cn=/"/g,Pn=/^(?:script|style|textarea|title)$/i,$t=e=>(n,...t)=>({_$litType$:e,strings:n,values:t}),h=$t(1),tl=$t(2),nl=$t(3),Q=Symbol.for("lit-noChange"),f=Symbol.for("lit-nothing"),Nn=new WeakMap,W=V.createTreeWalker(V,129);function Rn(e,n){if(!At(e)||!e.hasOwnProperty("raw"))throw Error("invalid template strings array");return kn!==void 0?kn.createHTML(n):n}var Sr=(e,n)=>{let t=e.length-1,i=[],r,s=n===2?"<svg>":n===3?"<math>":"",o=we;for(let a=0;a<t;a++){let l=e[a],d,c,u=-1,p=0;for(;p<l.length&&(o.lastIndex=p,c=o.exec(l),c!==null);)p=o.lastIndex,o===we?c[1]==="!--"?o=En:c[1]!==void 0?o=Tn:c[2]!==void 0?(Pn.test(c[2])&&(r=RegExp("</"+c[2],"g")),o=Y):c[3]!==void 0&&(o=Y):o===Y?c[0]===">"?(o=r??we,u=-1):c[1]===void 0?u=-2:(u=o.lastIndex-c[2].length,d=c[1],o=c[3]===void 0?Y:c[3]==='"'?Cn:In):o===Cn||o===In?o=Y:o===En||o===Tn?o=we:(o=Y,r=void 0);let m=o===Y&&e[a+1].startsWith("/>")?" ":"";s+=o===we?l+vr:u>=0?(i.push(d),l.slice(0,u)+Ln+l.slice(u)+K+m):l+K+(u===-2?a:m)}return[Rn(e,s+(e[t]||"<?>")+(n===2?"</svg>":n===3?"</math>":"")),i]},$e=class e{constructor({strings:n,_$litType$:t},i){let r;this.parts=[];let s=0,o=0,a=n.length-1,l=this.parts,[d,c]=Sr(n,t);if(this.el=e.createElement(d,i),W.currentNode=this.el.content,t===2||t===3){let u=this.el.content.firstChild;u.replaceWith(...u.childNodes)}for(;(r=W.nextNode())!==null&&l.length<a;){if(r.nodeType===1){if(r.hasAttributes())for(let u of r.getAttributeNames())if(u.endsWith(Ln)){let p=c[o++],m=r.getAttribute(u).split(K),_=/([.?@])?(.*)/.exec(p);l.push({type:1,index:s,name:_[2],strings:m,ctor:_[1]==="."?bt:_[1]==="?"?xt:_[1]==="@"?vt:le}),r.removeAttribute(u)}else u.startsWith(K)&&(l.push({type:6,index:s}),r.removeAttribute(u));if(Pn.test(r.tagName)){let u=r.textContent.split(K),p=u.length-1;if(p>0){r.textContent=Ke?Ke.emptyScript:"";for(let m=0;m<p;m++)r.append(u[m],Se()),W.nextNode(),l.push({type:2,index:++s});r.append(u[p],Se())}}}else if(r.nodeType===8)if(r.data===On)l.push({type:2,index:s});else{let u=-1;for(;(u=r.data.indexOf(K,u+1))!==-1;)l.push({type:7,index:s}),u+=K.length-1}s++}}static createElement(n,t){let i=V.createElement("template");return i.innerHTML=n,i}};function ae(e,n,t=e,i){if(n===Q)return n;let r=i!==void 0?t._$Co?.[i]:t._$Cl,s=Ae(n)?void 0:n._$litDirective$;return r?.constructor!==s&&(r?._$AO?.(!1),s===void 0?r=void 0:(r=new s(e),r._$AT(e,t,i)),i!==void 0?(t._$Co??=[])[i]=r:t._$Cl=r),r!==void 0&&(n=ae(e,r._$AS(e,n.values),r,i)),n}var yt=class{constructor(n,t){this._$AV=[],this._$AN=void 0,this._$AD=n,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(n){let{el:{content:t},parts:i}=this._$AD,r=(n?.creationScope??V).importNode(t,!0);W.currentNode=r;let s=W.nextNode(),o=0,a=0,l=i[0];for(;l!==void 0;){if(o===l.index){let d;l.type===2?d=new ke(s,s.nextSibling,this,n):l.type===1?d=new l.ctor(s,l.name,l.strings,this,n):l.type===6&&(d=new wt(s,this,n)),this._$AV.push(d),l=i[++a]}o!==l?.index&&(s=W.nextNode(),o++)}return W.currentNode=V,r}p(n){let t=0;for(let i of this._$AV)i!==void 0&&(i.strings!==void 0?(i._$AI(n,i,t),t+=i.strings.length-2):i._$AI(n[t])),t++}},ke=class e{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(n,t,i,r){this.type=2,this._$AH=f,this._$AN=void 0,this._$AA=n,this._$AB=t,this._$AM=i,this.options=r,this._$Cv=r?.isConnected??!0}get parentNode(){let n=this._$AA.parentNode,t=this._$AM;return t!==void 0&&n?.nodeType===11&&(n=t.parentNode),n}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(n,t=this){n=ae(this,n,t),Ae(n)?n===f||n==null||n===""?(this._$AH!==f&&this._$AR(),this._$AH=f):n!==this._$AH&&n!==Q&&this._(n):n._$litType$!==void 0?this.$(n):n.nodeType!==void 0?this.T(n):wr(n)?this.k(n):this._(n)}O(n){return this._$AA.parentNode.insertBefore(n,this._$AB)}T(n){this._$AH!==n&&(this._$AR(),this._$AH=this.O(n))}_(n){this._$AH!==f&&Ae(this._$AH)?this._$AA.nextSibling.data=n:this.T(V.createTextNode(n)),this._$AH=n}$(n){let{values:t,_$litType$:i}=n,r=typeof i=="number"?this._$AC(n):(i.el===void 0&&(i.el=$e.createElement(Rn(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===r)this._$AH.p(t);else{let s=new yt(r,this),o=s.u(this.options);s.p(t),this.T(o),this._$AH=s}}_$AC(n){let t=Nn.get(n.strings);return t===void 0&&Nn.set(n.strings,t=new $e(n)),t}k(n){At(this._$AH)||(this._$AH=[],this._$AR());let t=this._$AH,i,r=0;for(let s of n)r===t.length?t.push(i=new e(this.O(Se()),this.O(Se()),this,this.options)):i=t[r],i._$AI(s),r++;r<t.length&&(this._$AR(i&&i._$AB.nextSibling,r),t.length=r)}_$AR(n=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);n!==this._$AB;){let i=$n(n).nextSibling;$n(n).remove(),n=i}}setConnected(n){this._$AM===void 0&&(this._$Cv=n,this._$AP?.(n))}},le=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(n,t,i,r,s){this.type=1,this._$AH=f,this._$AN=void 0,this.element=n,this.name=t,this._$AM=r,this.options=s,i.length>2||i[0]!==""||i[1]!==""?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=f}_$AI(n,t=this,i,r){let s=this.strings,o=!1;if(s===void 0)n=ae(this,n,t,0),o=!Ae(n)||n!==this._$AH&&n!==Q,o&&(this._$AH=n);else{let a=n,l,d;for(n=s[0],l=0;l<s.length-1;l++)d=ae(this,a[i+l],t,l),d===Q&&(d=this._$AH[l]),o||=!Ae(d)||d!==this._$AH[l],d===f?n=f:n!==f&&(n+=(d??"")+s[l+1]),this._$AH[l]=d}o&&!r&&this.j(n)}j(n){n===f?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,n??"")}},bt=class extends le{constructor(){super(...arguments),this.type=3}j(n){this.element[this.name]=n===f?void 0:n}},xt=class extends le{constructor(){super(...arguments),this.type=4}j(n){this.element.toggleAttribute(this.name,!!n&&n!==f)}},vt=class extends le{constructor(n,t,i,r,s){super(n,t,i,r,s),this.type=5}_$AI(n,t=this){if((n=ae(this,n,t,0)??f)===Q)return;let i=this._$AH,r=n===f&&i!==f||n.capture!==i.capture||n.once!==i.once||n.passive!==i.passive,s=n!==f&&(i===f||r);r&&this.element.removeEventListener(this.name,this,i),s&&this.element.addEventListener(this.name,this,n),this._$AH=n}handleEvent(n){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,n):this._$AH.handleEvent(n)}},wt=class{constructor(n,t,i){this.element=n,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(n){ae(this,n)}};var Ar=St.litHtmlPolyfillSupport;Ar?.($e,ke),(St.litHtmlVersions??=[]).push("3.3.3");var Fn=(e,n,t)=>{let i=t?.renderBefore??n,r=i._$litPart$;if(r===void 0){let s=t?.renderBefore??null;i._$litPart$=r=new ke(n.insertBefore(Se(),s),s,void 0,t??{})}return r._$AI(e),r};var kt=globalThis,E=class extends U{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let n=super.createRenderRoot();return this.renderOptions.renderBefore??=n.firstChild,n}update(n){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(n),this._$Do=Fn(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return Q}};E._$litElement$=!0,E.finalized=!0,kt.litElementHydrateSupport?.({LitElement:E});var $r=kt.litElementPolyfillSupport;$r?.({LitElement:E});(kt.litElementVersions??=[]).push("4.2.2");var Ge="alert_redux",N=["emergency","critical","warning","notice","informational"],kr={emergency:"Emergency",critical:"Critical",warning:"Warning",notice:"Notice",informational:"Informational"},zn=`component.${Ge}.entity.${Ge}.alert`;function ce(e,n){return e?.localize?.(`${zn}.state_attributes.priority.state.${n}`)||kr[n]}function Ye(e,n){return e?.localize?.(`${zn}.state.${n}`)||Nt[n]||n}var Er={emergency:"mdi:alarm-light",critical:"mdi:alert-octagon",warning:"mdi:alert",notice:"mdi:alert-circle-outline",informational:"mdi:information-outline"},We=e=>e.state==="active"||e.state==="ack",Ee=e=>e.state==="latched",Et=e=>We(e)||Ee(e),X=e=>e.startsWith(`${Ge}.`),J=e=>{if(typeof e!="string"||!e)return null;let n=new Date(e);return Number.isNaN(n.getTime())?null:n},j=e=>typeof e=="string"?e:null,je=e=>Array.isArray(e)?e.map(String):[];function Tr(e){let n=e.attributes,t=N.includes(n.priority)?n.priority:"informational";return{entityId:e.entity_id,state:e.state,name:j(n.friendly_name)??e.entity_id,icon:j(n.icon)??Er[t],priority:t,kind:j(n.kind)??"",acknowledgeable:n.acknowledgeable!==!1,latching:n.latching===!0,userDismissable:n.user_dismissable===!0,message:j(n.message),displayMessage:j(n.display_message),firingSince:J(n.firing_since),lastFired:J(n.last_fired),lastEnded:J(n.last_ended),fireCount:typeof n.fire_count=="number"?n.fire_count:0,eventExpires:J(n.event_expires),noDataSince:J(n.no_data_since),missingInputs:Array.isArray(n.missing_inputs)?n.missing_inputs.map(String):[],snoozedUntil:J(n.snoozed_until),disabledUntil:J(n.disabled_until),supersededBy:je(n.superseded_by),buttons:je(n.buttons),unlockButtons:je(n.buttons_require_unlock),generatedBy:j(n.generated_by)}}function Tt(e,n){let t=j(e?.attributes.generator_name);if(t)return t;let i=j(e?.attributes.friendly_name);return i?i.replace(/^Alert Redux generator /,""):n}function Ve(e,n){if(!n||!n.entity_id.startsWith("sensor."))return!1;let t=e.entities?.[n.entity_id]?.platform;return(t===void 0||t===Ge)&&"targets"in n.attributes&&Array.isArray(n.attributes.alerts)}var Un=e=>Object.values(e.states).filter(n=>Ve(e,n)).map(n=>({entityId:n.entity_id,name:Tt(n,n.entity_id),alerts:je(n.attributes.alerts)})),de=e=>Object.values(e.states).filter(n=>X(n.entity_id)).map(Tr),Dn=e=>e?.getTime()??0,Mn={active:0,latched:1,ack:2};function It(e,n){return N.indexOf(e.priority)-N.indexOf(n.priority)||(Mn[e.state]??0)-(Mn[n.state]??0)||Dn(n.firingSince??n.lastEnded)-Dn(e.firingSince??e.lastEnded)||e.name.localeCompare(n.name)}function Ct(e){let n=new Set(e.map(s=>s.entityId)),t=s=>!s.supersededBy.some(o=>n.has(o)),i=new Map,r=[];for(let s of e){if(!t(s))continue;let o={alert:s,superseded:[]};i.set(s.entityId,o),r.push(o)}for(let s of e){if(t(s))continue;let o=e.find(a=>i.has(a.entityId)&&s.supersededBy.includes(a.entityId));o?i.get(o.entityId).superseded.push(s):r.push({alert:s,superseded:[]})}return r}function Bn(e,n){return N.indexOf(e.priority)-N.indexOf(n.priority)||e.name.localeCompare(n.name)}var Nt={idle:"Idle",active:"Active",ack:"Acknowledged",latched:"Latched",no_data:"No data",disabled:"Disabled"},Hn={manual:"Manual",state:"State",on_off:"On/off",threshold:"Threshold",template:"Template",alert_state:"Alert state",trigger:"Trigger",event:"Bus event"},Lt=(e,n)=>e.name.localeCompare(n.name),qe=[15,30,60,120,240];function Kn(e){if(!Array.isArray(e))return qe;let n=e.map(Number).filter(t=>t>0);return n.length?n:qe}var jn=e=>e.displayMessage??e.message;function Gn(e,n=Date.now()){if(!e.eventExpires||!e.lastFired)return null;let t=e.eventExpires.getTime()-e.lastFired.getTime();return t<=0?null:Math.min(1,Math.max(0,(e.eventExpires.getTime()-n)/t))}function Qe(e){return(Array.isArray(e)?e:e==null?[]:[e]).map(String).filter(t=>t!=="")}function qn(e,n,t){return!n.length&&!t.length?!0:!(!e||n.length&&!(e.area_id&&n.includes(e.area_id))||t.length&&!(e.labels??[]).some(i=>t.includes(i)))}function Yn(e){let n=Qe(e).filter(t=>N.includes(t));return new Set(n.length?n:N)}function pe(e,n){let t=Math.floor(Math.max(0,n)/6e4);if(t<1)return e.text("time.less_than_a_minute");if(t<60)return e.unit(t,"minute");let i=Math.floor(t/60);if(i<24)return t%60?e.units([[i,"hour"],[t%60,"minute"]]):e.unit(i,"hour");let r=Math.floor(i/24);return i%24?e.units([[r,"day"],[i%24,"hour"]]):e.unit(r,"day")}var he=(e,n,t=Date.now())=>pe(e,t-n.getTime()),Qn=(e,n,t=Date.now())=>pe(e,Math.ceil((n.getTime()-t)/6e4)*6e4),Wn=new Map;function Te(e,n){let t=`${e}|${JSON.stringify(n)}`,i=Wn.get(t);return i||Wn.set(t,i=new Intl.DateTimeFormat(e,n)),i}var ue=e=>e?.locale?.time_zone==="server"?e.config?.time_zone:void 0;function Ir(e){let n=e?.locale?.time_format??"language";if(n==="12"||n==="24")return n==="12";let t=n==="system"?void 0:e?.locale?.language;return new Date(2023,0,1,22).toLocaleString(t).includes("10")}var Jn=e=>({hour:"numeric",minute:"2-digit",hourCycle:Ir(e)?"h12":"h23",timeZone:ue(e)});function Je(e,n){let t=Te("en-US",{year:"numeric",month:"numeric",day:"numeric",hour:"numeric",minute:"numeric",second:"numeric",hourCycle:"h23",timeZone:n}).formatToParts(e);return Object.fromEntries(t.map(({type:i,value:r})=>[i,Number(r)]))}function Xe(e,n){let t=Je(new Date,ue(e)),i=Je(n,ue(e)),r=t.year===i.year&&t.month===i.month&&t.day===i.day;return Te(e?.locale?.language,{...r?{}:{month:"short",day:"numeric"},...Jn(e)}).format(n)}function Ot(e,n){let t=e?.locale?.language,i=e?.locale?.date_format??"language",r={year:"numeric",month:"numeric",day:"numeric"},s={...Jn(e),second:"2-digit"};if(i==="language")return Te(t,{...r,...s}).format(n);let o=Te(i==="system"?void 0:t,{...r,timeZone:ue(e)}),a=o.format(n);if(i==="DMY"||i==="MDY"||i==="YMD"){let l=Object.fromEntries(o.formatToParts(n).reverse().map(({type:c,value:u})=>[c,u])),d={D:l.day,M:l.month,Y:l.year};a=[...i].map(c=>d[c]).join(l.literal)}return`${a}, ${Te(t,s).format(n)}`}var Vn=e=>String(e).padStart(2,"0");function Xn(e){let n=Je(new Date,ue(e)),t=new Date(Date.UTC(n.year,n.month-1,n.day+1));return`${t.getUTCFullYear()}-${Vn(t.getUTCMonth()+1)}-${Vn(t.getUTCDate())}T08:00`}function Zn(e,n){let t=ue(e);if(!t)return new Date(n);let i=new Date(`${n}Z`).getTime();if(Number.isNaN(i))return new Date(NaN);let r=s=>{let o=Je(new Date(s),t);return Date.UTC(o.year,o.month-1,o.day,o.hour,o.minute,o.second)-s};return new Date(i-r(i-r(i)))}var Ze={time:{two_units:"{larger} {smaller}",less_than_a_minute:"less than a minute"},main:{description:"Shows firing Alert Redux alerts, and lets you acknowledge them.",none_firing:"No alerts are firing.",none_match:"No firing alerts match the filters.",hidden:{one:"{count} alert hidden by the filters",other:"{count} alerts hidden by the filters"},disabled:{one:"{count} alert disabled",other:"{count} alerts disabled"},superseded:{one:"{count} superseded alert",other:"{count} superseded alerts"},filters:"Filters",hide_acknowledged:"Hide acknowledged",updated:"Alert Redux has been updated to {version}. Reload to use the new card.",reload:"Reload",firing_for:"firing for {duration} (since {time})",stopped_ago:"stopped {duration} ago (at {time})",fired:{other:"fired {count}\xD7"},unacknowledged:"Unacknowledged",unacknowledged_hint:"Stopped firing without being acknowledged; kept until it is",missing:"Missing: {inputs}",waiting:"Waiting for data",no_data_for:"for {duration}",ends_at:"Ends at {time}",dismiss:"Dismiss",acknowledge:"Acknowledge",unacknowledge_hint:"Remove the acknowledgement",confirm_button:'Run "{label}"?',confirm:"Confirm",snooze:"Snooze",snoozed:"Snoozed \xB7 {duration}",snoozed_until:"Snoozed until {time}",snooze_for:"Snooze for",snooze_again_for:"Snooze again for",keep_acknowledged:"Keep acknowledged",keep_acknowledged_hint:"Stay acknowledged until the alert stops firing",unsnooze:"Unsnooze",unsnooze_hint:"Remove the snooze and the acknowledgement"},main_editor:{snooze_durations:"Snooze durations",snooze_durations_help:"The snooze menu, in minutes. Leave empty for {durations}.",areas:"Only these areas",areas_help:"The card shows only alerts in these areas. Leave empty for every alert.",labels:"Only these labels",labels_help:"The card shows only alerts with one of these labels. Leave empty for every alert.",hide_acknowledged:"Start with acknowledged alerts hidden",priorities:"Start with only these priorities shown",priorities_help:"The priorities shown when the card loads; the card's own buttons change them. Leave empty for all."},admin:{name:"Alert Redux admin",description:"Lists every Alert Redux alert, shows its settings, exports and imports definitions, and lets admins add, edit, delete, disable, enable, and suspend alerts.",export:"Export",import:"Import",add_alert:"Add alert",add_generator:"Add generator",none_configured:"No alerts are configured.",empty_generators:"Generators with no alerts",empty_generator:"Generator \xB7 no matching entities",summary:"Settings summary",summary_of:"Settings summary of {name}",edit_name:"Edit {name}",delete_name:"Delete {name}",previous_page:"Previous page",next_page:"Next page",page:"Page {page} of {pages}",generated_kind:"{kind}, {generated}",generated:"generated",generated_by:"Generated by {name}",until:"until {time}",snoozed_until:"snoozed until {time}",stopped:"stopped {time}",since:"since {time}",no_data_for:"for {duration}",superseded_by:"superseded by {name}",superseded_by_more:"superseded by {name} +{more}",superseded_by_all:"Superseded by {names}",suspend:"Suspend",suspend_for:"Suspend for",until_choice:"Until\u2026",suspend_until:"Suspend until",delete_alert_title:"Delete alert?",delete_generator_title:"Delete generator?",delete_alert:"This deletes {name}. Its history stays in the logbook.",delete_generator:"This deletes {name} and all the alerts it makes. Its history stays in the logbook.",delete_referrers:"Alerts that refer to it will keep working but get a Repairs issue: {names}."},admin_editor:{page_size:"Alerts per page",page_size_help:"The list is paged, by priority, with this many alerts on a page. Leave empty for one page of every alert."},forms:{add_alert:"Add an alert",add_generator:"Add a generator",unavailable:"This page can't show Home Assistant's forms. Use the Alert Redux page in Home Assistant's settings instead.",open_settings:"Open Alert Redux settings",loading:"Loading\u2026",working:"Working\u2026"},transfer:{summary_title:"Settings summary",export_title:"Export definitions",import_title:"Import definitions",summary:"Summary",definition:"Definition (YAML)",press_to_copy:"Press {keys} to copy",export_hint:"This is what the import action takes. Notifier groups are written by name and aren't included.",import_hint:"Paste definitions exported from Alert Redux (YAML or JSON), or choose a file. Everything is checked first: if anything is wrong, nothing is imported.",definitions:"Definitions to import",overwrite:"Replace alerts and generators that already exist",check:"Check",import:"Import",invalid_yaml:"This isn't valid YAML or JSON: {error}",checked:"Checked. Nothing has been changed.",imported:"Imported.",would_create:"Would create: {names}",created:"Created: {names}",would_replace:"Would replace: {names}",replaced:"Replaced: {names}",unchanged:"Already the same: {names}"},settings:{heading:"{name} ({kind})",heading_generator:"{name} (generator of {kind})",kind:{manual:"manual alert",state:"state alert",on_off:"on/off alert",threshold:"threshold alert",template:"template alert",alert_state:"alert state alert",trigger:"trigger alert",event:"bus event alert"},priority:{emergency:"emergency",critical:"critical",warning:"warning",notice:"notice",informational:"informational"},priority_acknowledgeable:"Priority: {priority}, acknowledgeable",priority_not_acknowledgeable:"Priority: {priority}, can't be acknowledged",latching:"Kept until acknowledged, even once it stops firing",alert_names:"Alert names: {template}",targets:"Targets: {targets}",targets_none:"Targets: none",target_labels:"labels: {items}",target_areas:"areas: {items}",target_domains:"domains: {items}",target_device_classes:"device classes: {items}",target_pattern:"entity ID matches {pattern}",target_exclude:"excluding {items}",clauses:"{first}; {rest}",subject:"Subject: {entity}",fires_when:"Fires when: {condition}",target_entity:"the target entity",target_alert:"the target alert",manual:"Fired and dismissed by actions (fire, dismiss)",dismissable:"Dismissable from the card",ends_by_itself:"Ends by itself",ends_by_itself_after:"Ends by itself after {duration}",state:'{entity} is "{state}"',template:"This template is true: {template}",alert_state:"{alert} is in state {states}",template_value:"the value of this template: {template}",attribute_value:"{entity} attribute {attribute}",above:"{value} is above {maximum}",below:"{value} is below {minimum}",above_or_below:"{value} is above {maximum} or below {minimum}",hysteresis:"{condition} (ends {hysteresis} inside the limit)",turns_on_template:"Turns on when this template becomes true: {template}",turns_on_triggers:"Turns on when one of these fires: {triggers}",turns_on_both:"Turns on when one of these fires while this template is true ({template}): {triggers}",turns_off_template:"Turns off when this template becomes true: {template}",turns_off_triggers:"Turns off when one of these fires: {triggers}",turns_off_both:"Turns off when one of these fires while this template is true ({template}): {triggers}",triggers:"Fires on: {triggers}",event:"Fires on the event {event}",event_with_data:"Fires on the event {event} with data {data}",only_while:"Only while this template is true: {template}",delay_on:"Fires after the condition has held for {duration}",delay_off:"Ends after it has been false for {duration}",no_data_grace:"No-data grace period: {duration}",stays_firing:"Stays firing for {duration}",stays_firing_default:"Stays firing for the priority's default duration",title:'On title: "{text}"',message:'On message: "{text}"',display_message:'Card message: "{text}"',reminder_title:'Reminder title: "{text}"',reminder_message:'Reminder message: "{text}"',done_title:'Done title: "{text}"',done_message:'Done message: "{text}"',notifies:"Notifies: {groups}",notifies_default:"Notifies: the default groups",notifies_none:"Notifies: no groups",reminders:"Reminders: gaps of {gaps} min, the last gap repeating",reminders_default:"Reminders: the default schedule",reminders_none:"Reminders: none",throttle:{other:"Throttle: at most {count} per {minutes} min"},throttle_none:"Throttle: not throttled",buttons:"Notification buttons: {labels}",button_unlocked:"{label} (unlocked phone only)",snooze_button:"Snooze button: {duration}",supersedes:"Supersedes: {alerts}",other_generator:"{name} (generator)",propagates_acknowledge:"{other} \u2014 acknowledging it also acknowledges this alert",propagates_snooze:"{other} \u2014 acknowledging it also snoozes this alert for {duration}",proxy_switch:"Voice proxies: switch",proxy_snooze:"Voice proxies: snooze button",proxy_both:"Voice proxies: switch and snooze button"}};var Nr={day:"d",hour:"h",minute:"min",second:"s"},ni=/\{(\w+)\}/g;function et(e,n){let t=e;for(let i of n.split(".")){if(typeof t!="object")return;t=t[i]}return t}var tt=class{constructor(n,t){this.language=n,this._table=t,this._english=n.split("-")[0]==="en"}text(n,t={}){return ei(this._phrase(n),t)}rich(n,t){return this._phrase(n).split(ni).map((i,r)=>r%2?t[i]??`{${i}}`:i)}plural(n,t,i={}){let r=et(this._table,n),s=typeof r=="object"?r:et(Ze,n),o=s[new Intl.PluralRules(this.language).select(t)]??s.other;return ei(o,{count:t,...i})}_phrase(n){let t=et(this._table,n);return typeof t=="string"?t:String(et(Ze,n)??n)}unit(n,t,i="short"){let r={maximumFractionDigits:3,useGrouping:!1},s=this._english&&i==="short"?Nr[t]:void 0;return s?`${new Intl.NumberFormat(this.language,r).format(n)} ${s}`:new Intl.NumberFormat(this.language,{...r,style:"unit",unit:t,unitDisplay:i}).format(n)}units(n){return n.map(([t,i])=>this.unit(t,i)).reduce((t,i)=>this.text("time.two_units",{larger:t,smaller:i}))}list(n){return new Intl.ListFormat(this.language,{type:this._english?"unit":"conjunction"}).format(n)}orList(n){return new Intl.ListFormat(this.language,{type:"disjunction"}).format(n)}};function ei(e,n){return e.replace(ni,(t,i)=>i in n?String(n[i]):t)}var Pt=new tt("en",Ze),Lr=6e4,Dt=new Map,Rt=new Map,ti=new Map,Ft=new Set,ii;function ri(e,n){let t=Rt.get(n);return t||(Date.now()-(ti.get(n)??-1/0)<Lr?Promise.resolve():(t=(async()=>{try{let i=await e.callWS({type:"alert_redux/phrases",language:n});Dt.set(n,new tt(i.language,i.phrases));for(let r of Ft)r()}catch{ti.set(n,Date.now())}finally{Rt.delete(n)}})(),Rt.set(n,t),t))}function Z(e){if(!e)return Pt;ii=e;let n=e.locale?.language??"en";if(n==="en")return Pt;let t=Dt.get(n);return t||ri(e,n),t??Pt}function ee(){return document.querySelector("home-assistant")?.hass??ii}async function nt(e){let n=e?.locale?.language??"en";return e&&n!=="en"&&!Dt.has(n)&&await ri(e,n),Z(e)}var M=class{constructor(n){this._changed=()=>this._host.requestUpdate("phrases",null);this._host=n,n.addController(this)}get phrases(){return Z(this._host.hass)}hostConnected(){Ft.add(this._changed)}hostDisconnected(){Ft.delete(this._changed)}},it=(e,n)=>e.locale!==n.locale||e.localize!==n.localize||e.config?.time_zone!==n.config?.time_zone,Or={cancel:"Cancel",close:"Close",copied:"Copied",copy:"Copy",delete:"Delete",disable:"Disable",download:"Download",edit:"Edit",enable:"Enable",submit:"Submit"},A=(e,n)=>e?.localize?.(`ui.common.${n}`)||Or[n];var z=R`
  :host {
    --ar-emergency: var(--alert-redux-emergency-color, #e53935);
    --ar-critical: var(--alert-redux-critical-color, #fb8c00);
    --ar-warning: var(--alert-redux-warning-color, #fdd835);
    --ar-notice: var(--alert-redux-notice-color, #43a047);
    --ar-informational: var(--alert-redux-informational-color, #1e88e5);
    --ar-stripe-dark: #212121;
    display: block;
  }

  .p-emergency { --c: var(--ar-emergency); }
  .p-critical { --c: var(--ar-critical); }
  .p-warning { --c: var(--ar-warning); }
  .p-notice { --c: var(--ar-notice); }
  .p-informational { --c: var(--ar-informational); }

  button {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 18px;
    border: 1px solid var(--divider-color);
    background: transparent;
    color: var(--primary-text-color);
    font: inherit;
    font-size: 0.875rem;
    font-weight: 500;
    cursor: pointer;
    --mdc-icon-size: 18px;
  }
  button:hover {
    background: color-mix(in srgb, var(--primary-text-color) 6%, transparent);
  }
  button:focus-visible {
    outline: 2px solid var(--primary-color);
    outline-offset: 2px;
  }
  button:disabled {
    opacity: 0.5;
    cursor: default;
  }
  button.primary {
    border-color: transparent;
    background: var(--primary-color);
    color: var(--text-primary-color, #fff);
  }
  button.primary:hover {
    background: color-mix(in srgb, var(--primary-color) 85%, #000);
  }

  button .caret {
    margin: 0 -6px 0 -4px;
  }
  button.snoozed {
    border-color: color-mix(in srgb, var(--primary-color) 60%, var(--divider-color));
    background: color-mix(in srgb, var(--primary-color) 10%, transparent);
  }

  /* A row of choices opened below a control, e.g. snooze durations. */
  .choices {
    display: flex;
    flex-wrap: wrap;
    justify-content: flex-end;
    align-items: center;
    gap: 6px;
    padding-top: 8px;
    border-top: 1px dashed var(--divider-color);
  }
  .choices .label {
    flex-basis: 100%;
    text-align: right;
    font-size: 0.85rem;
    color: var(--secondary-text-color);
  }
  .choices .break {
    flex-basis: 100%;
    height: 0;
  }
  button.chip-button {
    padding: 4px 12px;
    border-radius: 14px;
    font-size: 0.8rem;
    --mdc-icon-size: 16px;
  }

  .section-title {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 4px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--secondary-text-color);
    --mdc-icon-size: 16px;
  }
`,si=R`
  .content {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 16px;
  }
  .content.has-header {
    padding-top: 0;
  }

  /* --- One firing alert --- */
  .alert {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 12px 12px 12px 22px;
    border: 1px solid var(--divider-color);
    border-radius: 12px;
    background: color-mix(in srgb, var(--c) 6%, transparent);
    overflow: hidden;
  }

  .alert::before {
    content: "";
    position: absolute;
    inset: 0 auto 0 0;
    width: 8px;
    background: var(--c);
  }

  /* Warning: caution striping on the bar. */
  .alert.p-warning::before {
    width: 10px;
    background: repeating-linear-gradient(
      -45deg,
      var(--c) 0 6px,
      var(--ar-stripe-dark) 6px 12px
    );
  }
  .alert.p-warning {
    padding-left: 24px;
  }

  /* Emergency and Critical: a glow in the priority colour. It's drawn outside the
     box, so the box itself doesn't clip it; an active Emergency pulses. */
  .alert.p-emergency,
  .alert.p-critical {
    overflow: visible;
    border-color: var(--c);
  }
  .alert.p-emergency::before,
  .alert.p-critical::before {
    border-radius: 11px 0 0 11px;
  }
  .alert.p-emergency {
    box-shadow: 0 0 14px 2px color-mix(in srgb, var(--c) 55%, transparent);
  }
  .alert.p-critical {
    box-shadow: 0 0 10px 1px color-mix(in srgb, var(--c) 45%, transparent);
  }
  .alert.p-emergency.active {
    animation: glow-pulse 2s ease-in-out infinite;
  }
  @keyframes glow-pulse {
    0%, 100% { box-shadow: 0 0 8px 1px color-mix(in srgb, var(--c) 45%, transparent); }
    50% { box-shadow: 0 0 20px 5px color-mix(in srgb, var(--c) 70%, transparent); }
  }
  @media (prefers-reduced-motion: reduce) {
    .alert.p-emergency.active { animation: none; }
  }

  /* Acknowledged: the same colours, with the emphasis toned down. */
  .alert.ack {
    background: color-mix(in srgb, var(--c) 3%, transparent);
  }
  .alert.ack.p-emergency,
  .alert.ack.p-critical {
    border-color: color-mix(in srgb, var(--c) 50%, var(--divider-color));
    box-shadow: 0 0 5px 0 color-mix(in srgb, var(--c) 25%, transparent);
  }
  .alert.ack::before {
    opacity: 0.55;
  }
  .alert.ack .chip {
    opacity: 0.7;
  }

  /* Latched: stopped firing, but kept until acknowledged (spec §10). A dashed
     border in the priority colour, without the glow: it still wants
     attention, though nothing is happening now. */
  .alert.latched {
    border-style: dashed;
    border-color: var(--c);
    box-shadow: none;
  }
  .badge.latched {
    background: color-mix(in srgb, var(--c) 18%, transparent);
  }

  /* Event alerts: the time left, as a bar along the foot of the box that drains
     as the duration runs out. It moves a step per render, smoothed by the
     transition. */
  .progress {
    position: absolute;
    inset: auto 0 0 0;
    height: 4px;
    border-radius: 0 0 11px 11px;
    overflow: hidden;
    background: color-mix(in srgb, var(--c) 15%, transparent);
  }
  .progress-fill {
    height: 100%;
    background: var(--c);
    transition: width 1s linear;
  }
  .alert.p-warning .progress-fill {
    background: color-mix(in oklch, var(--c) 80%, #000);
  }
  .alert.ack .progress-fill {
    opacity: 0.55;
  }
  @media (prefers-reduced-motion: reduce) {
    .progress-fill { transition: none; }
  }

  .head {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .chip {
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    border: 2px solid var(--c);
    background: color-mix(in srgb, var(--c) 15%, transparent);
    color: var(--c);
    cursor: pointer;
    --mdc-icon-size: 22px;
  }
  /* Yellow and orange are hard to read on a light card; darken the glyph. */
  .light .p-warning .chip,
  .light .p-critical .chip {
    color: color-mix(in oklch, var(--c) 60%, #000);
  }

  .title {
    min-width: 0;
  }
  .name {
    font-weight: 600;
    font-size: 1.05rem;
    line-height: 1.3;
    color: var(--primary-text-color);
    cursor: pointer;
    overflow-wrap: anywhere;
  }
  .meta {
    font-size: 0.85rem;
    color: var(--secondary-text-color);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    column-gap: 6px;
  }

  .badge {
    display: inline-flex;
    align-items: center;
    gap: 3px;
    padding: 0 6px;
    border-radius: 8px;
    font-size: 0.75rem;
    line-height: 1.4rem;
    background: color-mix(in srgb, var(--warning-color, #ffa600) 18%, transparent);
    color: var(--primary-text-color);
    --mdc-icon-size: 14px;
  }

  .message {
    color: var(--primary-text-color);
    white-space: pre-line;
    overflow-wrap: anywhere;
  }

  .controls {
    display: flex;
    flex-wrap: wrap;
    justify-content: flex-end;
    gap: 8px;
  }

  .filters {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .filters .chip-button[aria-pressed="true"] {
    background: color-mix(in srgb, var(--primary-color) 14%, transparent);
    border-color: color-mix(in srgb, var(--primary-color) 60%, var(--divider-color));
  }
  .filters .chip-button[aria-pressed="false"] {
    opacity: 0.55;
  }
  .filters .dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--c);
  }

  .confirm {
    display: inline-flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    font-size: 0.875rem;
  }

  /* --- Superseded alerts, behind a disclosure under their superseder --- */
  .superseded {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin: -4px 0 0 16px;
  }
  button.disclosure {
    align-self: flex-start;
    padding: 2px 8px 2px 2px;
    border: none;
    background: none;
    color: var(--secondary-text-color);
    font-size: 0.85rem;
    --mdc-icon-size: 18px;
  }
  button.disclosure:hover {
    color: var(--primary-text-color);
  }

  /* --- Empty state, no-data section, version banner --- */
  .empty {
    color: var(--secondary-text-color);
    font-size: 0.9rem;
  }

  .no-data {
    display: flex;
    flex-direction: column;
    border: 1px dashed var(--divider-color);
    border-radius: 12px;
  }
  .no-data-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
    cursor: pointer;
    --mdc-icon-size: 20px;
  }
  .no-data-row + .no-data-row {
    border-top: 1px solid var(--divider-color);
  }
  .no-data-row ha-icon {
    color: var(--c);
    opacity: 0.8;
    flex-shrink: 0;
  }
  .no-data-row .text {
    min-width: 0;
    flex: 1;
  }
  .no-data-row .name {
    font-size: 0.95rem;
    font-weight: 500;
  }
  .no-data-row .meta {
    font-size: 0.8rem;
  }

  /* Disabled alerts aren't shown on this card, only counted (spec §13.1). */
  .disabled-line {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.85rem;
    color: var(--secondary-text-color);
    --mdc-icon-size: 16px;
  }

  .banner {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 12px;
    border-radius: 12px;
    background: color-mix(in srgb, var(--info-color, #039be5) 14%, transparent);
    color: var(--primary-text-color);
    font-size: 0.9rem;
  }
  .banner span {
    flex: 1;
    min-width: 0;
    overflow-wrap: anywhere;
  }
`;var Pr=3e4,Rr=1e3,Ie=class extends E{constructor(){super();this._hasProgress=!1;this._versionChecked=!1;this._localizer=new M(this);this._busy=new Set,this._expanded=new Set,this._hideAcknowledged=!1,this._priorities=new Set(N)}static getStubConfig(){return{}}static async getConfigForm(){let t=ee(),i=await nt(t),r=i.list(qe.map(String)),s={snooze_durations:i.text("main_editor.snooze_durations"),areas:i.text("main_editor.areas"),labels:i.text("main_editor.labels"),hide_acknowledged:i.text("main_editor.hide_acknowledged"),priorities:i.text("main_editor.priorities")},o={snooze_durations:i.text("main_editor.snooze_durations_help",{durations:r}),areas:i.text("main_editor.areas_help"),labels:i.text("main_editor.labels_help"),priorities:i.text("main_editor.priorities_help")};return{schema:[{name:"title",selector:{text:{}}},{name:"snooze_durations",selector:{text:{multiple:!0,type:"number",suffix:"min"}}},{name:"areas",selector:{area:{multiple:!0}}},{name:"labels",selector:{label:{multiple:!0}}},{name:"hide_acknowledged",selector:{boolean:{}}},{name:"priorities",selector:{select:{multiple:!0,mode:"list",options:N.map(a=>({value:a,label:ce(t,a)}))}}}],computeLabel:a=>s[a.name],computeHelper:a=>o[a.name]}}setConfig(t){this._config=t,this._hideAcknowledged=t.hide_acknowledged===!0,this._priorities=Yn(t.priorities)}get _p(){return this._localizer.phrases}_scoped(){if(!this.hass)return[];let t=Qe(this._config?.areas),i=Qe(this._config?.labels),r=de(this.hass);return this.hass.entities?r.filter(s=>qn(this.hass.entities[s.entityId],t,i)):r}getCardSize(){if(!this.hass)return 2;let t=this._scoped(),r=this._visible(Ct(t.filter(Et).sort(It))).reduce((a,l)=>a+3+(l.superseded.length?1+(this._expanded.has(l.alert.entityId)?l.superseded.length*3:0):0),0),s=t.filter(a=>a.state==="no_data").length,o=t.some(a=>a.state==="disabled");return 1+Math.max(1,r)+(s?1+s:0)+(o?1:0)}getGridOptions(){return{columns:12,min_columns:6}}connectedCallback(){super.connectedCallback(),this._tick=window.setInterval(()=>this.requestUpdate(),Pr)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._tick),window.clearTimeout(this._progressTick),this._progressTick=void 0}shouldUpdate(t){if(t.size!==1||!t.has("hass"))return!0;let i=t.get("hass");if(!i||!this.hass||i.themes?.darkMode!==this.hass.themes?.darkMode||it(i,this.hass)||i.entities!==this.hass.entities&&(this._config?.areas||this._config?.labels))return!0;let r=this.hass.states,s=i.states;for(let o in r)if(X(o)&&r[o]!==s[o])return!0;for(let o in s)if(X(o)&&!(o in r))return!0;return!1}updated(){this._hasProgress&&this._progressTick===void 0&&this.isConnected&&(this._progressTick=window.setTimeout(()=>{this._progressTick=void 0,this.requestUpdate()},Rr)),this.hass&&!this._versionChecked&&(this._versionChecked=!0,this._checkVersion())}async _checkVersion(){try{let{version:t}=await this.hass.callWS({type:"alert_redux/info"});t!=="1.5.0-beta.2.17"&&(this._serverVersion=t)}catch{}}render(){if(this._hasProgress=!1,!this.hass||!this._config)return f;let t=this._scoped(),i=t.filter(Et).sort(It),r=Ct(i),s=this._visible(r),o=r.reduce((p,m)=>p+1+m.superseded.length,0)-s.reduce((p,m)=>p+1+m.superseded.length,0),a=t.filter(p=>p.state==="no_data").sort(Bn),l=t.filter(p=>p.state==="disabled").length,d=this._config.title,c=this.hass.themes?.darkMode??!1,u=this._p;return h`
      <ha-card .header=${d||void 0}>
        <div class="content ${d?"has-header":""} ${c?"dark":"light"}">
          ${this._serverVersion?this._renderBanner(this._serverVersion):f}
          ${this._renderFilters(i)}
          ${s.length?s.map(p=>this._renderGroup(p)):h`<div class="empty">
                ${u.text(i.length?"main.none_match":"main.none_firing")}
              </div>`}
          ${o&&s.length?h`<div class="disabled-line">
                <ha-icon icon="mdi:filter-outline"></ha-icon>${u.plural("main.hidden",o)}
              </div>`:f}
          ${a.length?this._renderNoData(a):f}
          ${l?h`<div class="disabled-line">
                <ha-icon icon="mdi:bell-off-outline"></ha-icon>${u.plural("main.disabled",l)}
              </div>`:f}
        </div>
      </ha-card>
    `}_visible(t){return t.filter(({alert:i})=>this._priorities.has(i.priority)&&!(this._hideAcknowledged&&i.state==="ack"))}_renderFilters(t){let i=N.filter(s=>t.some(o=>o.priority===s)),r=t.some(s=>s.state==="ack");return i.length<2&&!r&&!this._hideAcknowledged?f:h`<div class="filters" role="group" aria-label=${this._p.text("main.filters")}>
      ${r||this._hideAcknowledged?h`<button
            class="chip-button"
            aria-pressed=${this._hideAcknowledged?"true":"false"}
            @click=${()=>this._hideAcknowledged=!this._hideAcknowledged}
          >
            <ha-icon icon="mdi:eye-off-outline"></ha-icon>${this._p.text("main.hide_acknowledged")}
          </button>`:f}
      ${i.length>1?i.map(s=>h`<button
              class="chip-button p-${s}"
              aria-pressed=${this._priorities.has(s)?"true":"false"}
              @click=${()=>this._togglePriority(s)}
            >
              <span class="dot"></span>${ce(this.hass,s)}
            </button>`):f}
    </div>`}_togglePriority(t){let i=new Set(this._priorities);i.delete(t)||i.add(t),this._priorities=i}_renderBanner(t){return h`
      <div class="banner" role="status">
        <ha-icon icon="mdi:update"></ha-icon>
        <span>${this._p.text("main.updated",{version:t})}</span>
        <button class="primary" @click=${()=>location.reload()}>
          ${this._p.text("main.reload")}
        </button>
      </div>
    `}_renderGroup(t){let i=t.superseded.length;if(!i)return this._renderAlert(t.alert);let r=t.alert.entityId,s=this._expanded.has(r);return h`
      ${this._renderAlert(t.alert)}
      <div class="superseded">
        <button
          class="disclosure"
          aria-expanded=${s?"true":"false"}
          @click=${()=>this._toggleExpanded(r)}
        >
          <ha-icon icon=${s?"mdi:chevron-down":"mdi:chevron-right"}></ha-icon>${this._p.plural("main.superseded",i)}
        </button>
        ${s?t.superseded.map(o=>this._renderAlert(o)):f}
      </div>
    `}_toggleExpanded(t){let i=new Set(this._expanded);i.delete(t)||i.add(t),this._expanded=i}_renderAlert(t){let i=this._p,r=jn(t),s=t.firingSince,o=Ee(t);return h`
      <div class="alert p-${t.priority} ${t.state}">
        <div class="head">
          <div class="chip" @click=${()=>this._moreInfo(t)}>
            <ha-icon .icon=${t.icon}></ha-icon>
          </div>
          <div class="title">
            <div class="name" @click=${()=>this._moreInfo(t)}>${t.name}</div>
            <div class="meta">
              <span>${ce(this.hass,t.priority)}</span>
              ${s?h`<span>·</span>
                    <span title=${Ot(this.hass,s)}
                      >${i.text("main.firing_for",{duration:he(i,s),time:this._time(s)})}</span
                    >`:f}
              ${o&&t.lastEnded?h`<span>·</span>
                    <span title=${Ot(this.hass,t.lastEnded)}
                      >${i.text("main.stopped_ago",{duration:he(i,t.lastEnded),time:this._time(t.lastEnded)})}</span
                    >`:f}
              ${t.fireCount>1?h`<span>·</span><span>${i.plural("main.fired",t.fireCount)}</span>`:f}
              ${o?h`<span
                    class="badge latched"
                    title=${i.text("main.unacknowledged_hint")}
                    ><ha-icon icon="mdi:pin-outline"></ha-icon>${i.text("main.unacknowledged")}</span
                  >`:f}
              ${t.noDataSince?h`<span
                    class="badge"
                    title=${this._missing(t)}
                    ><ha-icon icon="mdi:lan-disconnect"></ha-icon>${Ye(this.hass,"no_data")}</span
                  >`:f}
            </div>
          </div>
        </div>
        ${r?h`<div class="message">${r}</div>`:f}
        ${this._renderControls(t)}
        ${this._renderProgress(t)}
      </div>
    `}_renderProgress(t){let i=Gn(t);if(i===null||!t.eventExpires)return f;this._hasProgress=!0;let r=this._p.text("main.ends_at",{time:this._time(t.eventExpires)});return h`
      <div class="progress" title=${r}>
        <div class="progress-fill" style="width: ${(i*100).toFixed(2)}%"></div>
      </div>
    `}_renderControls(t){let i=this._busy.has(t.entityId),r=Ee(t),s=t.kind==="manual"&&t.userDismissable&&!r;if(!t.acknowledgeable&&!s&&!t.buttons.length)return f;let o=(t.state==="ack"||r)&&t.snoozedUntil,a=this._snoozeMenu===t.entityId,l=this._p;return h`
      <div class="controls">
        ${t.buttons.map(d=>this._renderButton(t,d,i))}
        ${s?h`<button
              ?disabled=${i}
              @click=${()=>this._call(t,"dismiss")}
            >
              <ha-icon icon="mdi:close"></ha-icon>${l.text("main.dismiss")}
            </button>`:f}
        ${t.acknowledgeable?h`<button
              class=${o?"snoozed":""}
              ?disabled=${i}
              aria-expanded=${a?"true":"false"}
              title=${o?l.text("main.snoozed_until",{time:this._time(t.snoozedUntil)}):l.text("main.snooze")}
              @click=${()=>this._toggleSnoozeMenu(t)}
            >
              <ha-icon icon="mdi:alarm-snooze"></ha-icon>${o?l.text("main.snoozed",{duration:Qn(l,t.snoozedUntil)}):l.text("main.snooze")}<ha-icon
                class="caret"
                icon=${a?"mdi:menu-up":"mdi:menu-down"}
              ></ha-icon>
            </button>`:f}
        ${!t.acknowledgeable||o&&!r?f:t.state==="ack"?h`<button
                ?disabled=${i}
                title=${l.text("main.unacknowledge_hint")}
                @click=${()=>this._call(t,"unack")}
              >
                <ha-icon icon="mdi:check-circle"></ha-icon>${Ye(this.hass,"ack")}
              </button>`:h`<button
                class="primary"
                ?disabled=${i}
                @click=${()=>this._call(t,"ack")}
              >
                <ha-icon icon="mdi:check"></ha-icon>${l.text("main.acknowledge")}
              </button>`}
      </div>
      ${a?this._renderSnoozeMenu(t,i):f}
    `}_renderButton(t,i,r){return this._confirm?.entityId===t.entityId&&this._confirm.label===i?h`<span class="confirm">
        ${this._p.text("main.confirm_button",{label:i})}
        <button class="primary" ?disabled=${r} @click=${()=>this._press(t,i)}>
          ${this._p.text("main.confirm")}
        </button>
        <button @click=${()=>this._confirm=void 0}>
          ${A(this.hass,"cancel")}
        </button>
      </span>`:h`<button
      ?disabled=${r}
      @click=${()=>t.unlockButtons.includes(i)?this._confirm={entityId:t.entityId,label:i}:this._press(t,i)}
    >
      <ha-icon icon="mdi:gesture-tap-button"></ha-icon>${i}
    </button>`}_press(t,i){this._confirm=void 0,this._call(t,"press_button",{label:i})}_renderSnoozeMenu(t,i){let r=t.state==="ack"&&t.snoozedUntil,s=Ee(t)&&t.snoozedUntil,o=this._p;return h`
      <div class="choices" role="group" aria-label=${o.text("main.snooze_for")}>
        <span class="label">${o.text(r||s?"main.snooze_again_for":"main.snooze_for")}</span>
        ${Kn(this._config?.snooze_durations).map(a=>h`<button
            class="chip-button"
            ?disabled=${i}
            @click=${()=>this._snooze(t,a)}
          >
            ${pe(o,a*6e4)}
          </button>`)}
        ${r?h`<span class="break"></span>
              <button
                class="chip-button"
                ?disabled=${i}
                title=${o.text("main.keep_acknowledged_hint")}
                @click=${()=>this._menuCall(t,"ack")}
              >
                <ha-icon icon="mdi:check-circle"></ha-icon>${o.text("main.keep_acknowledged")}
              </button>
              <button
                class="chip-button"
                ?disabled=${i}
                title=${o.text("main.unsnooze_hint")}
                @click=${()=>this._menuCall(t,"unack")}
              >
                <ha-icon icon="mdi:alarm-off"></ha-icon>${o.text("main.unsnooze")}
              </button>`:f}
      </div>
    `}_toggleSnoozeMenu(t){this._snoozeMenu=this._snoozeMenu===t.entityId?void 0:t.entityId}_snooze(t,i){this._snoozeMenu=void 0,this._call(t,"snooze",{duration:{minutes:i}})}_menuCall(t,i){this._snoozeMenu=void 0,this._call(t,i)}_time(t){return Xe(this.hass,t)}_missing(t){let i=this._p;return t.missingInputs.length?i.text("main.missing",{inputs:i.list(t.missingInputs)}):i.text("main.waiting")}_renderNoData(t){return h`
      <div class="section-title">
        <ha-icon icon="mdi:lan-disconnect"></ha-icon>${Ye(this.hass,"no_data")}
        (${t.length})
      </div>
      <div class="no-data">
        ${t.map(i=>h`
            <div class="no-data-row p-${i.priority}" @click=${()=>this._moreInfo(i)}>
              <ha-icon .icon=${i.icon}></ha-icon>
              <div class="text">
                <div class="name">${i.name}</div>
                <div class="meta">
                  ${this._missing(i)}${i.noDataSince?` \xB7 ${this._p.text("main.no_data_for",{duration:he(this._p,i.noDataSince)})}`:""}
                </div>
              </div>
            </div>
          `)}
      </div>
    `}async _call(t,i,r={}){if(this.hass){this._busy=new Set(this._busy).add(t.entityId);try{await this.hass.callService("alert_redux",i,{entity_id:t.entityId,...r})}catch{}finally{let s=new Set(this._busy);s.delete(t.entityId),this._busy=s}}}_moreInfo(t){this._fire("hass-more-info",{entityId:t.entityId})}_fire(t,i){this.dispatchEvent(new CustomEvent(t,{detail:i,bubbles:!0,composed:!0}))}};Ie.properties={hass:{attribute:!1},_config:{state:!0},_serverVersion:{state:!0},_busy:{state:!0},_snoozeMenu:{state:!0},_expanded:{state:!0},_confirm:{state:!0},_hideAcknowledged:{state:!0},_priorities:{state:!0}},Ie.styles=[z,si];customElements.get("alert-redux-card")||(customElements.define("alert-redux-card",Ie),window.customCards=window.customCards??[],window.customCards.push({type:"alert-redux-card",name:"Alert Redux",get description(){return Z(ee()).text("main.description")}}),console.info("%c ALERT-REDUX-CARD %c 1.5.0-beta.2.17 ","color:white;background:#b71c1c",""));var Ce=class extends E{constructor(){super();this._close=t=>{t.preventDefault(),this.dispatchEvent(new CustomEvent("closed"))};this.heading=""}firstUpdated(){this.renderRoot.querySelector("dialog")?.showModal()}render(){return h`
      <dialog
        aria-label=${this.heading}
        @click=${this._click}
        @close=${this._close}
        @cancel=${this._close}
      >
        <div class="inner">
          <h2>${this.heading}</h2>
          <div class="body"><slot></slot></div>
          <div class="actions"><slot name="actions"></slot></div>
        </div>
      </dialog>
    `}_click(t){t.target===t.currentTarget&&this._close(t)}};Ce.properties={heading:{type:String}},Ce.styles=[z,R`
      :host {
        display: contents;
      }
      dialog {
        box-sizing: border-box;
        width: calc(100% - 32px);
        max-width: 640px;
        max-height: calc(100% - 32px);
        padding: 0;
        border: none;
        border-radius: 16px;
        background: var(--card-background-color, #fff);
        color: var(--primary-text-color);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        overflow: hidden;
      }
      .inner {
        display: flex;
        flex-direction: column;
        gap: 12px;
        box-sizing: border-box;
        max-height: calc(100vh - 32px);
        padding: 20px;
      }
      dialog::backdrop {
        background: rgba(0, 0, 0, 0.5);
      }
      h2 {
        margin: 0;
        font-size: 1.25rem;
        font-weight: 500;
      }
      .body {
        display: flex;
        flex-direction: column;
        gap: 10px;
        min-height: 0;
        overflow: auto;
      }
      .actions {
        display: flex;
        flex-wrap: wrap;
        justify-content: flex-end;
        gap: 8px;
      }
    `];customElements.get("alert-redux-dialog")||customElements.define("alert-redux-dialog",Ce);var Mt="config/config_entries/subentries/flow";function oi(e,n,t,i){return e.callApi("POST",Mt,{handler:[n,t],...i?{subentry_id:i}:{}})}function ai(e,n,t){return e.callApi("POST",`${Mt}/${n}`,t)}function li(e,n){return e.callApi("DELETE",`${Mt}/${n}`)}function zt(e){let n={};for(let t of e){if(t.type==="expandable"){n[t.name]=zt(t.schema??[]);continue}let i=t.description?.suggested_value??t.default;i!=null&&(n[t.name]=i)}return n}function Ut(e){let n={};for(let[t,i]of Object.entries(e))i==null||i===""||(n[t]=typeof i=="object"&&!Array.isArray(i)?Ut(i):i);return n}async function ci(e){return(await e.callWS({type:"config_entries/get",domain:"alert_redux"}))[0]?.entry_id}async function Bt(e,n){let t=await e.callWS({type:"config/entity_registry/get",entity_id:n});return t.config_entry_id&&t.config_subentry_id?{entryId:t.config_entry_id,subentryId:t.config_subentry_id}:void 0}function di(e,n,t){return e.callWS({type:"config_entries/subentries/delete",entry_id:n,subentry_id:t})}var Ne="alert_redux",Fr=`/config/integrations/integration/${Ne}`;async function Dr(){if(customElements.get("ha-form"))return!0;try{let n=(await window.loadCardHelpers?.())?.createCardElement;await(await n?.({type:"entities",entities:[]}))?.constructor.getConfigElement?.()}catch{}return!!customElements.get("ha-form")}var ui=e=>e?.message??String(e),Le=class extends E{constructor(){super();this._localizer=new M(this);this._submit=()=>{this._send(Ut(this._data))};this._openSettings=()=>{history.pushState(null,"",Fr),window.dispatchEvent(new CustomEvent("location-changed")),this._finish()};this._cancel=()=>{let t=this._step;this.hass&&t&&(t.type==="form"||t.type==="menu")&&li(this.hass,t.flow_id).catch(()=>{}),this._finish()};this.subentryType="alert",this._data={},this._busy=!1,this._unavailable=!1}get _p(){return this._localizer.phrases}connectedCallback(){super.connectedCallback(),this._begin()}async _begin(){let t=this.hass;if(t){this._busy=!0;try{if(await Promise.all([t.loadBackendTranslation?.("config_subentries",Ne),t.loadBackendTranslation?.("selector",Ne)]),!await Dr()){this._unavailable=!0;return}this._setStep(await oi(t,this.entryId,this.subentryType,this.subentryId))}catch(i){this._error=ui(i)}finally{this._busy=!1}}}_setStep(t){if(this._error=void 0,t.type==="create_entry"||t.type==="abort"&&t.reason==="reconfigure_successful"){this._step=void 0,this.dispatchEvent(new CustomEvent("saved")),this._finish();return}this._step=t,t.type==="form"&&(this._data=zt(t.data_schema??[]))}_t(t,i){return this.hass?.localize?.(`component.${Ne}.config_subentries.${this.subentryType}.${t}`,i)??""}_stepText(t,i){return this._t(`step.${t.step_id}.${i}`,t.description_placeholders??void 0)}render(){let t=this._step,i=t&&this._stepText(t,"title")||(this.subentryId?A(this.hass,"edit"):this._p.text(this.subentryType==="alert"?"forms.add_alert":"forms.add_generator"));return h`
      <alert-redux-dialog .heading=${i} @closed=${this._cancel}>
        ${this._unavailable?this._renderUnavailable():this._renderStep(t)}
        ${this._error?h`<div class="error">${this._error}</div>`:f}
        <button slot="actions" @click=${this._cancel}>
          ${A(this.hass,t?.type==="abort"||this._unavailable?"close":"cancel")}
        </button>
        ${t?.type==="form"?h`<button slot="actions" class="primary" ?disabled=${this._busy} @click=${this._submit}>
              ${A(this.hass,"submit")}
            </button>`:f}
      </alert-redux-dialog>
    `}_renderUnavailable(){return h`
      <div class="description">${this._p.text("forms.unavailable")}</div>
      <button @click=${this._openSettings}>${this._p.text("forms.open_settings")}</button>
    `}_renderStep(t){if(!t)return this._busy?h`<div class="description">${this._p.text("forms.loading")}</div>`:f;let i=this._stepText(t,"description"),r=i?h`<ha-markdown class="description" breaks .content=${i}></ha-markdown>`:f;if(t.type==="menu"){let s=Array.isArray(t.menu_options)?t.menu_options:Object.keys(t.menu_options??{});return h`${r}
        <div class="menu">
          ${s.map(o=>h`<button
              ?disabled=${this._busy}
              @click=${()=>this._send({next_step_id:o})}
            >
              ${this._t(`step.${t.step_id}.menu_options.${o}`)||o}
            </button>`)}
        </div>`}if(t.type==="form"){let s=t.errors??{};return h`${r}
        <ha-form
          .hass=${this.hass}
          .data=${this._data}
          .schema=${t.data_schema??[]}
          .error=${s}
          .computeLabel=${this._label(t)}
          .computeHelper=${this._helper(t)}
          .localizeValue=${o=>this.hass?.localize?.(`component.${Ne}.selector.${o}`)??""}
          .computeError=${o=>this._t(`error.${o}`)||o}
          @value-changed=${o=>this._data=o.detail.value}
        ></ha-form>`}return t.type==="abort"?h`<div class="description">
        ${this._t(`abort.${t.reason}`)||t.reason}
      </div>`:h`<div class="description">${this._p.text("forms.working")}</div>`}_label(t){return(i,r,s)=>{let o=`step.${t.step_id}`;if(i.type==="expandable")return this._t(`${o}.sections.${i.name}.name`)||i.name;let a=s?.path?.[0],l=a?`${o}.sections.${a}.data.${i.name}`:`${o}.data.${i.name}`;return this._t(l)||i.name}}_helper(t){return(i,r)=>{let s=`step.${t.step_id}`,o=r?.path?.[0];return this._t(o?`${s}.sections.${o}.data_description.${i.name}`:`${s}.data_description.${i.name}`)}}async _send(t){let i=this._step;if(!(!this.hass||!i)){this._busy=!0;try{this._setStep(await ai(this.hass,i.flow_id,t))}catch(r){this._error=ui(r)}finally{this._busy=!1}}}_finish(){this.dispatchEvent(new CustomEvent("closed"))}};Le.properties={hass:{attribute:!1},subentryType:{type:String},entryId:{type:String},subentryId:{type:String},_step:{state:!0},_data:{state:!0},_error:{state:!0},_busy:{state:!0},_unavailable:{state:!0}},Le.styles=[z,R`
      .description {
        font-size: 0.9rem;
        color: var(--secondary-text-color);
        overflow-wrap: anywhere;
      }
      .menu {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .menu button {
        justify-content: flex-start;
        border-radius: 12px;
        text-align: left;
      }
      .error {
        padding: 8px 10px;
        border-radius: 8px;
        color: var(--primary-text-color);
        background: color-mix(in srgb, var(--error-color, #db4437) 14%, transparent);
        white-space: pre-wrap;
        overflow-wrap: anywhere;
      }
    `];customElements.get("alert-redux-flow-dialog")||customElements.define("alert-redux-flow-dialog",Le);var x=Symbol("NOT_RESOLVED");function I(e,n){return{tagName:e,nodeKind:"scalar",implicit:n.implicit??!1,matchByTagPrefix:n.matchByTagPrefix??!1,implicitFirstChars:n.implicitFirstChars??null,resolve:n.resolve,identify:n.identify,represent:n.represent??(t=>String(t)),representTagName:n.representTagName??(()=>e)}}function an(e,n){let t=n.finalize===void 0;return{tagName:e,nodeKind:"sequence",implicit:!1,matchByTagPrefix:n.matchByTagPrefix??!1,create:n.create,addItem:n.addItem,finalize:n.finalize??(i=>i),carrierIsResult:t,identify:n.identify,represent:n.represent??(i=>i),representTagName:n.representTagName??(()=>e)}}function ct(e,n){let t=n.finalize===void 0;return{tagName:e,nodeKind:"mapping",implicit:!1,matchByTagPrefix:n.matchByTagPrefix??!1,create:n.create,addPair:n.addPair,has:n.has,keys:n.keys,get:n.get,finalize:n.finalize??(i=>i),carrierIsResult:t,identify:n.identify,represent:n.represent??(i=>i),representTagName:n.representTagName??(()=>e)}}var Mr=I("tag:yaml.org,2002:str",{resolve:e=>e,identify:e=>typeof e=="string"}),zr=["","~","null","Null","NULL"],Ur=I("tag:yaml.org,2002:null",{implicit:!0,implicitFirstChars:["","~","n","N"],resolve:e=>zr.indexOf(e)!==-1?null:x,identify:e=>e===null,represent:()=>"null"}),Br=I("tag:yaml.org,2002:null",{implicit:!0,implicitFirstChars:["n"],resolve:(e,n)=>e==="null"||n&&e===""?null:x,identify:e=>e===null,represent:()=>"null"}),Hr=["","~","null","Null","NULL"],Kr=I("tag:yaml.org,2002:null",{implicit:!0,implicitFirstChars:["","~","n","N"],resolve:e=>Hr.indexOf(e)!==-1?null:x,identify:e=>e===null,represent:()=>"null"}),jr=["true","True","TRUE"],Gr=["false","False","FALSE"],qr=I("tag:yaml.org,2002:bool",{implicit:!0,implicitFirstChars:["t","T","f","F"],resolve:e=>jr.indexOf(e)!==-1?!0:Gr.indexOf(e)!==-1?!1:x,identify:e=>Object.prototype.toString.call(e)==="[object Boolean]",represent:e=>e?"true":"false"}),Yr=["true"],Wr=["false"],Vr=I("tag:yaml.org,2002:bool",{implicit:!0,implicitFirstChars:["t","f"],resolve:e=>Yr.indexOf(e)!==-1?!0:Wr.indexOf(e)!==-1?!1:x,identify:e=>Object.prototype.toString.call(e)==="[object Boolean]",represent:e=>e?"true":"false"}),Qr=["true","True","TRUE","y","Y","yes","Yes","YES","on","On","ON"],Jr=["false","False","FALSE","n","N","no","No","NO","off","Off","OFF"],Xr=I("tag:yaml.org,2002:bool",{implicit:!0,implicitFirstChars:["y","Y","n","N","t","T","f","F","o","O"],resolve:e=>Qr.indexOf(e)!==-1?!0:Jr.indexOf(e)!==-1?!1:x,identify:e=>Object.prototype.toString.call(e)==="[object Boolean]",represent:e=>e?"true":"false"}),Zr=new RegExp("^(?:0o[0-7]+|0x[0-9a-fA-F]+|[-+]?[0-9]+)$"),es=new RegExp("^(?:[-+]?0b[0-1]+|[-+]?0o[0-7]+|[-+]?0x[0-9a-fA-F]+|[-+]?[0-9]+)$");function ts(e){let n=e,t=1;return(n[0]==="-"||n[0]==="+")&&(n[0]==="-"&&(t=-1),n=n.slice(1)),n.startsWith("0b")?t*parseInt(n.slice(2),2):n.startsWith("0o")?t*parseInt(n.slice(2),8):n.startsWith("0x")?t*parseInt(n.slice(2),16):t*parseInt(n,10)}function ns(e,n){if(n){if(!es.test(e))return x}else if(!Zr.test(e))return x;let t=ts(e);return Number.isFinite(t)?t:x}var Ti=I("tag:yaml.org,2002:int",{implicit:!0,implicitFirstChars:["-","+",..."0123456789"],resolve:ns,identify:e=>Number.isInteger(e)&&!Object.is(e,-0)&&e.toString(10).indexOf("e")<0,represent:e=>e.toString(10)}),is=new RegExp("^-?(?:0|[1-9][0-9]*)$"),rs=new RegExp("^(?:[-+]?0b[0-1]+|[-+]?0o[0-7]+|[-+]?0x[0-9a-fA-F]+|[-+]?[0-9]+)$");function ss(e){let n=e,t=1;return(n[0]==="-"||n[0]==="+")&&(n[0]==="-"&&(t=-1),n=n.slice(1)),n.startsWith("0b")?t*parseInt(n.slice(2),2):n.startsWith("0o")?t*parseInt(n.slice(2),8):n.startsWith("0x")?t*parseInt(n.slice(2),16):t*parseInt(n,10)}function os(e,n){if(n){if(!rs.test(e))return x}else if(!is.test(e))return x;let t=ss(e);return Number.isFinite(t)?t:x}var as=I("tag:yaml.org,2002:int",{implicit:!0,implicitFirstChars:["-",..."0123456789"],resolve:os,identify:e=>Number.isInteger(e)&&!Object.is(e,-0)&&e.toString(10).indexOf("e")<0,represent:e=>e.toString(10)}),ls=new RegExp("^(?:[-+]?0b[0-1_]+|[-+]?0[0-7_]+|[-+]?0x[0-9a-fA-F_]+|[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+|[-+]?(?:0|[1-9][0-9_]*))$");function cs(e){let n=e.replace(/_/g,""),t=1;if((n[0]==="-"||n[0]==="+")&&(n[0]==="-"&&(t=-1),n=n.slice(1)),n.startsWith("0b"))return t*parseInt(n.slice(2),2);if(n.startsWith("0x"))return t*parseInt(n.slice(2),16);if(n.includes(":")){let i=0;for(let r of n.split(":"))i=i*60+Number(r);return t*i}return n!=="0"&&n[0]==="0"?t*parseInt(n,8):t*parseInt(n,10)}function ds(e){if(!ls.test(e))return x;let n=cs(e);return Number.isFinite(n)?n:x}var Wt=I("tag:yaml.org,2002:int",{implicit:!0,implicitFirstChars:["-","+",..."0123456789"],resolve:ds,identify:e=>Number.isInteger(e)&&!Object.is(e,-0)&&e.toString(10).indexOf("e")<0,represent:e=>e.toString(10)}),us=new RegExp("^(?:[-+]?[0-9]+(?:\\.[0-9]*)?(?:[eE][-+]?[0-9]+)?|[-+]?\\.[0-9]+(?:[eE][-+]?[0-9]+)?|[-+]?\\.(?:inf|Inf|INF)|\\.(?:nan|NaN|NAN))$"),ps=new RegExp("^(?:[-+]?\\.(?:inf|Inf|INF)|\\.(?:nan|NaN|NAN))$");function hs(e){if(!us.test(e))return x;let n=e.toLowerCase(),t=n[0]==="-"?-1:1;if("+-".includes(n[0])&&(n=n.slice(1)),n===".inf")return t===1?Number.POSITIVE_INFINITY:Number.NEGATIVE_INFINITY;if(n===".nan")return NaN;let i=t*parseFloat(n);return Number.isFinite(i)||ps.test(e)?i:x}function fs(e){if(isNaN(e))return".nan";if(e===Number.POSITIVE_INFINITY)return".inf";if(e===Number.NEGATIVE_INFINITY)return"-.inf";if(Object.is(e,-0))return"-0.0";let n=e.toString(10);return/^[-+]?[0-9]+e/.test(n)?n.replace("e",".e"):n}var Ii=I("tag:yaml.org,2002:float",{implicit:!0,implicitFirstChars:["-","+",".",..."0123456789"],resolve:hs,identify:e=>typeof e=="number"&&(!Number.isInteger(e)||Object.is(e,-0)||e.toString(10).indexOf("e")>=0),represent:fs}),ms=new RegExp("^-?(?:0|[1-9][0-9]*)(?:\\.[0-9]*)?(?:[eE][-+]?[0-9]+)?$"),gs=new RegExp("^(?:[-+]?[0-9]+(?:\\.[0-9]*)?(?:[eE][-+]?[0-9]+)?|[-+]?\\.[0-9]+(?:[eE][-+]?[0-9]+)?|[-+]?\\.(?:inf|Inf|INF)|\\.(?:nan|NaN|NAN))$");function _s(e,n){if(n){if(!gs.test(e))return x;let i=e.toLowerCase(),r=i[0]==="-"?-1:1;if("+-".includes(i[0])&&(i=i.slice(1)),i===".inf")return r===1?Number.POSITIVE_INFINITY:Number.NEGATIVE_INFINITY;if(i===".nan")return NaN;let s=r*parseFloat(i);return Number.isFinite(s)?s:x}if(!ms.test(e))return x;let t=Number(e);return Number.isFinite(t)?t:x}function ys(e){if(isNaN(e))return".nan";if(e===Number.POSITIVE_INFINITY)return".inf";if(e===Number.NEGATIVE_INFINITY)return"-.inf";if(Object.is(e,-0))return"-0.0";let n=e.toString(10);return/^[-+]?[0-9]+e/.test(n)?n.replace("e",".e"):n}var bs=I("tag:yaml.org,2002:float",{implicit:!0,implicitFirstChars:["-",..."0123456789"],resolve:_s,identify:e=>typeof e=="number"&&(!Number.isInteger(e)||Object.is(e,-0)||e.toString(10).indexOf("e")>=0),represent:ys}),xs=new RegExp("^(?:[-+]?(?:(?:[0-9][0-9_]*)?\\.[0-9_]*)(?:[eE][-+][0-9]+)?|[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+\\.[0-9_]*|[-+]?\\.(?:inf|Inf|INF)|\\.(?:nan|NaN|NAN))$"),vs=new RegExp("^(?:[-+]?\\.(?:inf|Inf|INF)|\\.(?:nan|NaN|NAN))$");function ws(e){if(!xs.test(e))return x;let n=e.toLowerCase().replace(/_/g,""),t=n[0]==="-"?-1:1;if("+-".includes(n[0])&&(n=n.slice(1)),n===".inf")return t===1?Number.POSITIVE_INFINITY:Number.NEGATIVE_INFINITY;if(n===".nan")return NaN;let i=0;if(n.includes(":")){for(let r of n.split(":"))i=i*60+Number(r);i*=t}else i=t*parseFloat(n);return Number.isFinite(i)||vs.test(e)?i:x}function Ss(e){if(isNaN(e))return".nan";if(e===Number.POSITIVE_INFINITY)return".inf";if(e===Number.NEGATIVE_INFINITY)return"-.inf";if(Object.is(e,-0))return"-0.0";let n=e.toString(10);return/^[-+]?[0-9]+e/.test(n)?n.replace("e",".e"):n}var Vt=I("tag:yaml.org,2002:float",{implicit:!0,implicitFirstChars:["-","+",".",..."0123456789"],resolve:ws,identify:e=>typeof e=="number"&&(!Number.isInteger(e)||Object.is(e,-0)||e.toString(10).indexOf("e")>=0),represent:Ss}),As=I("tag:yaml.org,2002:merge",{implicit:!0,implicitFirstChars:["<"],resolve:(e,n)=>e==="<<"||n&&e===""?"<<":x,identify:()=>!1}),$s=/^[A-Za-z0-9+/]*={0,2}$/;function ks(e){let n=e.replace(/\s/g,"");if(n.length%4!==0||!$s.test(n))return x;let t=atob(n),i=new Uint8Array(t.length);for(let r=0;r<t.length;r++)i[r]=t.charCodeAt(r);return i}function Es(e){let n="";for(let t=0;t<e.length;t++)n+=String.fromCharCode(e[t]);return btoa(n)}var Ts=I("tag:yaml.org,2002:binary",{resolve:ks,identify:e=>Object.prototype.toString.call(e)==="[object Uint8Array]",represent:Es}),Is=new RegExp("^([0-9][0-9][0-9][0-9])-([0-9][0-9])-([0-9][0-9])$"),Cs=new RegExp("^([0-9][0-9][0-9][0-9])-([0-9][0-9]?)-([0-9][0-9]?)(?:[Tt]|[ \\t]+)([0-9][0-9]?):([0-9][0-9]):([0-9][0-9])(?:\\.([0-9]*))?(?:[ \\t]*(Z|([-+])([0-9][0-9]?)(?::([0-9][0-9]))?))?$");function pi(e,n,t,i=0,r=0,s=0,o=0){let a=new Date(Date.UTC(e,n,t,i,r,s,o));return a.setUTCFullYear(e,n,t),a}function Ns(e){let n=Is.exec(e);if(n===null&&(n=Cs.exec(e)),n===null)return x;let t=+n[1],i=+n[2]-1,r=+n[3];if(!n[4]){let c=pi(t,i,r);return c.getUTCFullYear()!==t||c.getUTCMonth()!==i||c.getUTCDate()!==r?x:c}let s=+n[4],o=+n[5],a=+n[6],l=0;if(s>23||o>59||a>59)return x;if(n[7]){let c=n[7].slice(0,3);for(;c.length<3;)c+="0";l=+c}let d=pi(t,i,r,s,o,a,l);if(d.getUTCFullYear()!==t||d.getUTCMonth()!==i||d.getUTCDate()!==r)return x;if(n[9]){let c=+n[10],u=+(n[11]||0);if(c>23||u>59)return x;let p=(c*60+u)*6e4;d.setTime(d.getTime()-(n[9]==="-"?-p:p))}return d}var Ls=I("tag:yaml.org,2002:timestamp",{implicit:!0,implicitFirstChars:[..."0123456789"],resolve:Ns,identify:e=>e instanceof Date,represent:e=>e.toISOString()}),Os=an("tag:yaml.org,2002:seq",{create:()=>[],addItem:(e,n)=>{e.push(n)},identify:Array.isArray});function dt(e){if(e===null||typeof e!="object"||Array.isArray(e))return!1;let n=Object.getPrototypeOf(e);return n===null||n===Object.prototype}function Qt(e,n){let t={};for(let i of n)e[i]!==void 0&&(t[i]=e[i]);return t}var Ps=an("tag:yaml.org,2002:omap",{create:()=>({list:[],seen:new Set}),addItem:(e,n)=>{let t;if(n instanceof Map){if(n.size!==1)return"cannot resolve an ordered map item";t=n.keys().next().value}else if(dt(n)){let i=Object.keys(n);if(i.length!==1)return"cannot resolve an ordered map item";t=i[0]}else return"cannot resolve an ordered map item";return e.seen.has(t)?"duplicate key in ordered map":(e.seen.add(t),e.list.push(n),"")},finalize:e=>e.list,identify:()=>!1}),Rs=an("tag:yaml.org,2002:pairs",{create:()=>[],addItem:(e,n)=>{if(n instanceof Map)return n.size!==1?"cannot resolve a pairs item":(e.push(n.entries().next().value),"");if(Object.prototype.toString.call(n)!=="[object Object]")return"cannot resolve a pairs item";let t=n,i=Object.keys(t);return i.length!==1?"cannot resolve a pairs item":(e.push([i[0],t[i[0]]]),"")},identify:()=>!1}),Fs=ct("tag:yaml.org,2002:map",{create:()=>({}),identify:dt,represent:e=>{let n=new Map;for(let t of Object.keys(e))n.set(t,e[t]);return n},addPair:(e,n,t)=>{if(n!==null&&typeof n=="object")return"object-based map does not support complex keys";let i=String(n);return i==="__proto__"?Object.defineProperty(e,i,{value:t,enumerable:!0,configurable:!0,writable:!0}):e[i]=t,""},has:(e,n)=>n!==null&&typeof n=="object"?!1:Object.prototype.hasOwnProperty.call(e,String(n)),keys:e=>Object.keys(e),get:(e,n)=>{let t=String(n);return Object.prototype.hasOwnProperty.call(e,t)?e[t]:null}}),Ds=ct("tag:yaml.org,2002:set",{create:()=>new Set,identify:e=>e instanceof Set,represent:e=>{let n=new Map;for(let t of e)n.set(t,null);return n},addPair:(e,n,t)=>t!==null?"cannot resolve a set item":(e.add(n),""),has:(e,n)=>e.has(n),keys:e=>e.keys(),get:()=>null});function Ms(){return{scalar:Object.create(null),sequence:Object.create(null),mapping:Object.create(null)}}function zs(){return{scalar:[],sequence:[],mapping:[]}}function Us(e){let n=[];for(let t of e){let i=n.length;for(let r=0;r<n.length;r++){let s=n[r];if(s.nodeKind===t.nodeKind&&s.tagName===t.tagName&&s.matchByTagPrefix===t.matchByTagPrefix){i=r;break}}n[i]=t}return n}var ut=class Ci{constructor(n){P(this,"tags");P(this,"implicitScalarTags");P(this,"implicitScalarByFirstChar");P(this,"implicitScalarAnyFirstChar");P(this,"defaultScalarTag");P(this,"defaultSequenceTag");P(this,"defaultMappingTag");P(this,"exact");P(this,"prefix");let t=Us(n),i=[],r=Ms(),s=zs();for(let c of t){if(c.nodeKind==="scalar"&&c.implicit){if(c.matchByTagPrefix)throw new Error("Implicit scalar tags cannot match by tag prefix");i.push(c)}switch(c.nodeKind){case"scalar":c.matchByTagPrefix?s.scalar.push(c):r.scalar[c.tagName]=c;break;case"sequence":c.matchByTagPrefix?s.sequence.push(c):r.sequence[c.tagName]=c;break;case"mapping":c.matchByTagPrefix?s.mapping.push(c):r.mapping[c.tagName]=c;break}}let o=i.filter(c=>c.implicitFirstChars===null),a=new Set;for(let c of i)if(c.implicitFirstChars!==null)for(let u of c.implicitFirstChars)a.add(u);let l=new Map;for(let c of a)l.set(c,i.filter(u=>u.implicitFirstChars===null||u.implicitFirstChars.indexOf(c)!==-1));let d=r.scalar["tag:yaml.org,2002:str"];if(!d)throw new Error("schema does not define the default scalar tag (tag:yaml.org,2002:str)");this.tags=t,this.implicitScalarTags=i,this.implicitScalarByFirstChar=l,this.implicitScalarAnyFirstChar=o,this.defaultScalarTag=d,this.defaultSequenceTag=r.sequence["tag:yaml.org,2002:seq"],this.defaultMappingTag=r.mapping["tag:yaml.org,2002:map"],this.exact=r,this.prefix=s}lookupScalarTag(n){let t=this.exact.scalar[n];if(t)return t;for(let i of this.prefix.scalar)if(n.startsWith(i.tagName))return i}lookupSequenceTag(n){let t=this.exact.sequence[n];if(t)return t;for(let i of this.prefix.sequence)if(n.startsWith(i.tagName))return i}lookupMappingTag(n){let t=this.exact.mapping[n];if(t)return t;for(let i of this.prefix.mapping)if(n.startsWith(i.tagName))return i}resolveImplicitScalarTag(n){let t=this.implicitScalarByFirstChar.get(n.charAt(0))??this.implicitScalarAnyFirstChar;for(let r of t){let s=r.resolve(n,!1,r.tagName);if(s!==x)return{value:s,tag:r}}let i=this.defaultScalarTag;return{value:i.resolve(n,!1,i.tagName),tag:i}}withTags(...n){let t=[];for(let i of n)t=t.concat(i);return new Ci([...this.tags,...t])}},ln=new ut([Mr,Os,Fs]),Ml=new ut([...ln.tags,Br,Vr,as,bs]),Bs=new ut([...ln.tags,Ur,qr,Ti,Ii]),Hs=new ut([...ln.tags,Kr,Xr,Wt,Vt,Ls,As,Ts,Ps,Rs,Ds]),Ks=Hs.withTags({...Wt,resolve:(e,n,t)=>{let i=Wt.resolve(e,n,t);return i===x?Ti.resolve(e,n,t):i}},{...Vt,resolve:(e,n,t)=>{let i=Vt.resolve(e,n,t);return i===x?Ii.resolve(e,n,t):i}}),zl=ct("tag:yaml.org,2002:map",{create:()=>new Map,addPair:(e,n,t)=>(e.set(n,t),""),has:(e,n)=>e.has(n),keys:e=>e.keys(),get:(e,n)=>e.get(n),identify:e=>e instanceof Map||dt(e),represent:e=>{if(e instanceof Map)return e;let n=new Map,t=e;for(let i of Object.keys(t))n.set(i,t[i]);return n}});function hi(e){if(Array.isArray(e)){let n=Array.prototype.slice.call(e);for(let t=0;t<n.length;t++){if(Array.isArray(n[t]))return null;typeof n[t]=="object"&&Object.prototype.toString.call(n[t])==="[object Object]"&&(n[t]="[object Object]")}return String(n)}return typeof e=="object"&&Object.prototype.toString.call(e)==="[object Object]"?"[object Object]":String(e)}var Ul=ct("tag:yaml.org,2002:map",{create:()=>({}),identify:dt,represent:e=>{let n=new Map;for(let t of Object.keys(e))n.set(t,e[t]);return n},addPair:(e,n,t)=>{let i=hi(n);return i===null?"nested arrays are not supported inside keys":(i==="__proto__"?Object.defineProperty(e,i,{value:t,enumerable:!0,configurable:!0,writable:!0}):e[i]=t,"")},has:(e,n)=>{let t=hi(n);return t!==null&&Object.prototype.hasOwnProperty.call(e,t)},keys:e=>Object.keys(e),get:(e,n)=>{let t=String(n);return Object.prototype.hasOwnProperty.call(e,t)?e[t]:null}}),js={maxLength:79,indent:1,linesBefore:3,linesAfter:2};function Ht(e,n,t,i,r){let s="",o="",a=Math.floor(r/2)-1;return i-n>a&&(s=" ... ",n=i-a+s.length),t-i>a&&(o=" ...",t=i+a-o.length),{str:s+e.slice(n,t).replace(/\t/g,"\u2192")+o,pos:i-n+s.length}}function Kt(e,n){return" ".repeat(Math.max(n-e.length,0))+e}function Gs(e,n){if(!e.buffer)return null;let t={...js,...n},i=/\r?\n|\r|\0/g,r=[0],s=[],o,a=-1;for(;o=i.exec(e.buffer);)s.push(o.index),r.push(o.index+o[0].length),e.position<=o.index&&a<0&&(a=r.length-2);a<0&&(a=r.length-1);let l="",d=Math.min(e.line+t.linesAfter,s.length).toString().length,c=t.maxLength-(t.indent+d+3);for(let p=1;p<=t.linesBefore&&!(a-p<0);p++){let m=Ht(e.buffer,r[a-p],s[a-p],e.position-(r[a]-r[a-p]),c);l=`${" ".repeat(t.indent)}${Kt((e.line-p+1).toString(),d)} | ${m.str}
${l}`}let u=Ht(e.buffer,r[a],s[a],e.position,c);l+=`${" ".repeat(t.indent)}${Kt((e.line+1).toString(),d)} | ${u.str}
`,l+=`${"-".repeat(t.indent+d+3+u.pos)}^
`;for(let p=1;p<=t.linesAfter&&!(a+p>=s.length);p++){let m=Ht(e.buffer,r[a+p],s[a+p],e.position-(r[a]-r[a+p]),c);l+=`${" ".repeat(t.indent)}${Kt((e.line+p+1).toString(),d)} | ${m.str}
`}return l.replace(/\n$/,"")}function fi(e,n){let t="";return e.mark?(e.mark.name&&(t+=`in "${e.mark.name}" `),t+=`(${e.mark.line+1}:${e.mark.column+1})`,!n&&e.mark.snippet&&(t+=`

${e.mark.snippet}`),`${e.reason} ${t}`):e.reason}var G=class Ni extends Error{constructor(t,i){super();P(this,"reason");P(this,"mark");this.name="YAMLException",this.reason=t,this.mark=i,this.message=fi(this,!1),Error.captureStackTrace&&Error.captureStackTrace(this,this.constructor)}toString(t){return`${this.name}: ${fi(this,t)}`}static throwAt(t,i,r,s=""){let o=0,a=0;for(let d=0;d<i;d++){let c=t.charCodeAt(d);c===10?(o++,a=d+1):c===13&&(o++,t.charCodeAt(d+1)===10&&d++,a=d+1)}let l={name:s,buffer:t,position:i,line:o,column:i-a};throw l.snippet=Gs(l),new Ni(r,l)}},w={DOCUMENT:1,SEQUENCE:2,MAPPING:3,SCALAR:4,ALIAS:5,POP:6},y={PLAIN:1,SINGLE_QUOTED:2,DOUBLE_QUOTED:3,LITERAL_BLOCK:4,FOLDED_BLOCK:5},L={BLOCK:1,FLOW:2},O={CLIP:1,STRIP:2,KEEP:3},qs=-1;function mi(e){switch(e){case 48:return"\0";case 97:return"\x07";case 98:return"\b";case 116:return"	";case 9:return"	";case 110:return`
`;case 118:return"\v";case 102:return"\f";case 114:return"\r";case 101:return"\x1B";case 32:return" ";case 34:return'"';case 47:return"/";case 92:return"\\";case 78:return"\x85";case 95:return"\xA0";case 76:return"\u2028";case 80:return"\u2029";default:return""}}var Li=new Array(256),Oi=new Array(256);for(let e=0;e<256;e++)Li[e]=mi(e)?1:0,Oi[e]=mi(e);function Ys(e){return e<=65535?String.fromCharCode(e):String.fromCharCode((e-65536>>10)+55296,(e-65536&1023)+56320)}function Ws(e){return e>=48&&e<=57?e-48:(e|32)-97+10}function Vs(e){return e===120?2:e===117?4:8}function st(e,n,t){let i=0;for(;n<t;){let r=e.charCodeAt(n);if(r===10)i++,n++;else if(r===13)i++,n++,e.charCodeAt(n)===10&&n++;else if(r===32||r===9)n++;else break}return{position:n,breaks:i}}function cn(e){return e===1?" ":`
`.repeat(e-1)}function Qs(e,n,t){let i="",r=n,s=n,o=n;for(;r<t;){let a=e.charCodeAt(r);if(a===10||a===13){i+=e.slice(s,o);let l=st(e,r,t);i+=cn(l.breaks),r=s=o=l.position}else r++,a!==32&&a!==9&&(o=r)}return i+e.slice(s,o)}function Js(e,n,t){let i="",r=n,s=n,o=n;for(;r<t;){let a=e.charCodeAt(r);if(a===39)i+=e.slice(s,r)+"'",r+=2,s=o=r;else if(a===10||a===13){i+=e.slice(s,o);let l=st(e,r,t);i+=cn(l.breaks),r=s=o=l.position}else r++,a!==32&&a!==9&&(o=r)}return i+e.slice(s,t)}function Xs(e,n,t){let i="",r=n,s=n,o=n;for(;r<t;){let a=e.charCodeAt(r);if(a===92){i+=e.slice(s,r),r++;let l=e.charCodeAt(r);if(l===10||l===13)r=st(e,r,t).position;else if(l<256&&Li[l])i+=Oi[l],r++;else{let d=Vs(l),c=0;for(;d>0;d--){r++;let u=Ws(e.charCodeAt(r));c=(c<<4)+u}i+=Ys(c),r++}s=o=r}else if(a===10||a===13){i+=e.slice(s,o);let l=st(e,r,t);i+=cn(l.breaks),r=s=o=l.position}else r++,a!==32&&a!==9&&(o=r)}return i+e.slice(s,t)}function gi(e,n,t,i,r,s){let o=i<0?0:i,a=e.slice(n,t).replace(/\r\n?/g,`
`),l=a===""?[]:(a.endsWith(`
`)?a.slice(0,-1):a).split(`
`),d="",c=!1,u=0,p=!1;for(let m of l){let _=0;for(;_<o&&m.charCodeAt(_)===32;)_++;if(i<0||_>=m.length){u++;continue}let b=m.slice(o),S=b.charCodeAt(0);s?S===32||S===9?(p=!0,d+=`
`.repeat(c?1+u:u)):p?(p=!1,d+=`
`.repeat(u+1)):u===0?c&&(d+=" "):d+=`
`.repeat(u):d+=`
`.repeat(c?1+u:u),d+=b,c=!0,u=0}return r===O.KEEP?d+=`
`.repeat(c?1+u:u):r!==O.STRIP&&c&&(d+=`
`),d}function Zs(e,n){if(n.valueStart===qs)return"";let{valueStart:t,valueEnd:i}=n;if(n.fast)return e.slice(t,i);switch(n.style){case y.SINGLE_QUOTED:return Js(e,t,i);case y.DOUBLE_QUOTED:return Xs(e,t,i);case y.LITERAL_BLOCK:return gi(e,t,i,n.indent,n.chomping,!1);case y.FOLDED_BLOCK:return gi(e,t,i,n.indent,n.chomping,!0);default:return Qs(e,t,i)}}var eo=Object.assign(Object.create(null),{"!":"!","!!":"tag:yaml.org,2002:"});function jt(e){return encodeURI(e).replace(/!/g,"%21")}function Pi(e,n){if(e.startsWith("!<")&&e.endsWith(">"))return decodeURIComponent(e.slice(2,-1));let t=e.indexOf("!",1),i=t===-1?"!":e.slice(0,t+1),r=n?.[i]??eo[i]??i;return decodeURIComponent(r)+decodeURIComponent(e.slice(i.length))}function Ri(e){let n=e;return n.charCodeAt(0)===33?(n=n.slice(1),`!${jt(n)}`):n.slice(0,18)==="tag:yaml.org,2002:"?`!!${jt(n.slice(18))}`:`!<${jt(n)}>`}var fe=-1,to="tag:yaml.org,2002:merge",dn={filename:"",schema:Bs,json:!1,maxTotalMergeKeys:1e4,maxAliases:-1};function no(e){return"tagStart"in e&&e.tagStart!==fe?e.tagStart:"anchorStart"in e&&e.anchorStart!==fe?e.anchorStart:"valueStart"in e&&e.valueStart!==fe?e.valueStart:"start"in e?e.start:0}function k(e,n){G.throwAt(e.source,e.position,n,e.filename)}function Fi(e,n,t,i){try{return t.finalize(i)}catch(r){if(r instanceof G)throw r;G.throwAt(e.source,n,r instanceof Error?r.message:String(r),e.filename)}}function io(e,n){let t=Zs(e.source,n),i=n.tagStart===fe?"":e.source.slice(n.tagStart,n.tagEnd),r=e.schema.defaultScalarTag;if(i!==""){if(i==="!")return{value:t,tag:r};let s=Pi(i,e.tagHandlers),o=e.schema.lookupScalarTag(s);if(o){let l=o.resolve(t,!0,s);return l===x&&k(e,`cannot resolve a node with !<${s}> explicit tag`),{value:l,tag:o}}let a=e.schema.lookupMappingTag(s)??e.schema.lookupSequenceTag(s);if(a){t!==""&&k(e,`cannot resolve a node with !<${s}> explicit tag`);let l=a.create(s);return{value:a.carrierIsResult?l:Fi(e,e.position,a,l),tag:a}}k(e,`unknown scalar tag !<${s}>`)}return n.style===y.PLAIN?e.schema.resolveImplicitScalarTag(t):{value:r.resolve(t,!1,r.tagName),tag:r}}function _i(e,n,t){let i=n.tagStart===fe?"":e.source.slice(n.tagStart,n.tagEnd);return i===""||i==="!"?t:Pi(i,e.tagHandlers)}function Di(e){return e.nodeKind==="mapping"}function yi(e){e.totalMergeKeys++,e.maxTotalMergeKeys!==-1&&e.totalMergeKeys>e.maxTotalMergeKeys&&k(e,`merge keys exceeded maxTotalMergeKeys (${e.maxTotalMergeKeys})`)}function bi(e,n,t,i){yi(e);for(let r of i.keys(t)){if(yi(e),n.tag.has(n.value,r))continue;let s=n.tag.addPair(n.value,r,i.get(t,r));s&&k(e,s),n.overridable??=new Set,n.overridable.add(r)}}function ro(e,n,t,i){if(e.position=n.keyPosition,Di(i))bi(e,n,t,i);else if(i.nodeKind==="sequence"&&Array.isArray(t)){t.length>100&&k(e,"abnormal merge sequence size");for(let r of t){let s=e.nodeTags.get(r);s||k(e,"cannot merge mappings; the provided source object is unacceptable"),bi(e,n,r,s)}}else k(e,"cannot merge mappings; the provided source object is unacceptable")}function so(e,n,t,i,r){if(e.position=n.keyPosition,n.keyIsMerge){ro(e,n,i,r);return}!e.json&&n.tag.has(n.value,t)&&!n.overridable?.has(t)&&k(e,"duplicated mapping key");let s=n.tag.addPair(n.value,t,i);s&&k(e,s),n.overridable?.delete(t)}function Gt(e,n,t){let i=e.frames[e.frames.length-1];if(i.kind==="document")i.value=n,i.hasValue=!0;else if(i.kind==="sequence"){Di(t)&&e.nodeTags.set(n,t);let r=i.tag.addItem(i.value,n,i.index++);r&&k(e,r)}else if(i.hasKey){let r=i.key;i.key=void 0,i.hasKey=!1,so(e,i,r,n,t)}else i.key=n,i.keyPosition=e.position,i.hasKey=!0,i.keyIsMerge=t.tagName===to}function qt(e,n,t,i,r){if(n.anchorStart!==fe){let s={value:t,tag:i,isValueFinal:r};return e.anchors.set(e.source.slice(n.anchorStart,n.anchorEnd),s),s}return null}function oo(e,n){let t={...dn,...n,events:e,documents:[],eventIndex:0,position:0,frames:[],anchors:new Map,nodeTags:new Map,tagHandlers:Object.create(null),totalMergeKeys:0,aliasCount:0};for(;t.eventIndex<t.events.length;){let i=t.events[t.eventIndex++];switch(t.position=no(i),i.type){case w.DOCUMENT:t.anchors=new Map,t.nodeTags=new Map,t.aliasCount=0,t.tagHandlers=Object.create(null);for(let r of i.directives)r.kind==="tag"&&(t.tagHandlers[r.handle]=r.prefix);t.frames.push({kind:"document",position:t.position,value:void 0,hasValue:!1});break;case w.SCALAR:{let{value:r,tag:s}=io(t,i);qt(t,i,r,s,!0),Gt(t,r,s);break}case w.SEQUENCE:{let r=_i(t,i,"tag:yaml.org,2002:seq"),s=t.schema.lookupSequenceTag(r);s||k(t,`unknown sequence tag !<${r}>`);let o=s.create(r),a=qt(t,i,o,s,s.carrierIsResult);t.frames.push({kind:"sequence",position:t.position,value:o,tag:s,anchor:a,index:0});break}case w.MAPPING:{let r=_i(t,i,"tag:yaml.org,2002:map"),s=t.schema.lookupMappingTag(r);s||k(t,`unknown mapping tag !<${r}>`);let o=s.create(r),a=qt(t,i,o,s,s.carrierIsResult);t.frames.push({kind:"mapping",position:t.position,value:o,tag:s,anchor:a,key:void 0,keyPosition:t.position,hasKey:!1,keyIsMerge:!1,overridable:null});break}case w.ALIAS:{t.maxAliases!==-1&&++t.aliasCount>t.maxAliases&&k(t,`aliases exceeded maxAliases (${t.maxAliases})`);let r=t.source.slice(i.anchorStart,i.anchorEnd),s=t.anchors.get(r);s||k(t,`unidentified alias "${r}"`),s.isValueFinal||k(t,`recursive alias "${r}" is not supported for tag ${s.tag.tagName} because it uses finalize()`),Gt(t,s.value,s.tag);break}case w.POP:{let r=t.frames.pop();if(r.kind==="mapping"&&r.hasKey&&(t.position=r.keyPosition,k(t,"incomplete mapping pair in event stream")),r.kind==="document")t.documents.push(r.value);else{let s=r.tag.carrierIsResult?r.value:Fi(t,r.position,r.tag,r.value);r.anchor&&(r.anchor.value=s,r.anchor.isValueFinal=!0),Gt(t,s,r.tag)}break}}}return t.documents}var v=-1,Mi=Object.prototype.hasOwnProperty,_e=1,Jt=2,zi=3,ot=4,ao=/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x84\x86-\x9F\uFFFE\uFFFF]|[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?:[^\uD800-\uDBFF]|^)[\uDC00-\uDFFF]/,lo=/[,\[\]{}]/,Ui=/^(?:!|!!|![0-9A-Za-z-]+!)$/,Xt=String.raw`(?:%[0-9A-Fa-f]{2}|[0-9A-Za-z\-#;/?:@&=+$,_.!~*'()\[\]])`,Bi=String.raw`(?:%[0-9A-Fa-f]{2}|[0-9A-Za-z\-#;/?:@&=+$.~*'()_])`,co=new RegExp(`^(?:${Xt})*$`),uo=new RegExp(`^(?:${Bi})+$`),po=new RegExp(`^(?:!(?:${Xt})*|${Bi}(?:${Xt})*)$`),un={filename:"",maxDepth:100};function ho(e,n,t){e.events.push({type:w.DOCUMENT,explicitStart:n,explicitEnd:t,directives:e.directives})}function Hi(e,n,t,i,r,s,o){e.events.push({type:w.SEQUENCE,start:n,anchorStart:t,anchorEnd:i,tagStart:r,tagEnd:s,style:o})}function Zt(e,n,t,i,r,s,o){e.events.push({type:w.MAPPING,start:n,anchorStart:t,anchorEnd:i,tagStart:r,tagEnd:s,style:o})}function xi(e,n){e.events.splice(n.eventsLength,0,{type:w.MAPPING,start:n.position,anchorStart:v,anchorEnd:v,tagStart:v,tagEnd:v,style:L.FLOW})}function be(e,n,t,i,r,s,o,a,l=O.CLIP,d=-1,c=!1){e.events.push({type:w.SCALAR,valueStart:n,valueEnd:t,anchorStart:i,anchorEnd:r,tagStart:s,tagEnd:o,style:a,chomping:l,indent:d,fast:c})}function fo(e,n,t){e.events.push({type:w.ALIAS,anchorStart:n,anchorEnd:t})}function me(e){e.events.push({type:w.POP})}function C(e){be(e,v,v,v,v,v,v,y.PLAIN)}function vi(){return{anchorStart:v,anchorEnd:v,tagStart:v,tagEnd:v}}function ge(e){return{position:e.position,line:e.line,lineStart:e.lineStart,lineIndent:e.lineIndent,firstTabInLine:e.firstTabInLine,eventsLength:e.events.length}}function ne(e,n){e.position=n.position,e.line=n.line,e.lineStart=n.lineStart,e.lineIndent=n.lineIndent,e.firstTabInLine=n.firstTabInLine,e.events.length=n.eventsLength}function g(e,n){G.throwAt(e.input.slice(0,e.length),e.position,n,e.filename)}function $(e){return e===10||e===13}function re(e){return e===9||e===32}function D(e){return re(e)||$(e)}function B(e){return e===0||D(e)}function se(e){return e===44||e===91||e===93||e===123||e===125}function mo(e){return e>=48&&e<=57?e-48:-1}function go(e){if(e>=48&&e<=57)return e-48;let n=e|32;return n>=97&&n<=102?n-97+10:-1}function _o(e){return e===120?2:e===117?4:e===85?8:0}function yo(e){return e===48||e===97||e===98||e===116||e===9||e===110||e===118||e===102||e===114||e===101||e===32||e===34||e===47||e===92||e===78||e===95||e===76||e===80}function at(e){e.input.charCodeAt(e.position)===10?e.position++:(e.position++,e.input.charCodeAt(e.position)===10&&e.position++),e.line++,e.lineStart=e.position,e.lineIndent=0,e.firstTabInLine=-1}function T(e,n){let t=0,i=e.input.charCodeAt(e.position),r=e.position===e.lineStart||D(e.input.charCodeAt(e.position-1));for(;i!==0;){for(;re(i);)r=!0,i===9&&e.firstTabInLine===-1&&(e.firstTabInLine=e.position),i=e.input.charCodeAt(++e.position);if(n&&r&&i===35)do i=e.input.charCodeAt(++e.position);while(!$(i)&&i!==0);if(!$(i))break;for(at(e),t++,r=!0,i=e.input.charCodeAt(e.position);i===32;)e.lineIndent++,i=e.input.charCodeAt(++e.position)}return t}function ye(e,n=e.position){let t=e.input.charCodeAt(n);if((t===45||t===46)&&t===e.input.charCodeAt(n+1)&&t===e.input.charCodeAt(n+2)){let i=e.input.charCodeAt(n+3);return i===0||D(i)}return!1}function Ki(e){e.position===e.lineStart&&e.input.charCodeAt(e.position)===65279&&(e.position++,e.lineStart=e.position)}function pn(e){if(e.position!==e.lineStart)return!1;if(ye(e))return!0;if(e.input.charCodeAt(e.position)!==65279)return!1;let n=ge(e);Ki(e),T(e,!0);let t=e.input.charCodeAt(e.position),i=e.position===e.lineStart&&(t===37||t===45&&ye(e));return ne(e,n),i}function wi(e){let n=e.input.charCodeAt(e.position);for(;n!==0&&!$(n);)n=e.input.charCodeAt(++e.position)}function ji(e,n,t){ao.test(e.input.slice(n,t))&&g(e,"the stream contains non-printable characters")}function bo(e,n,t){if(e.input.charCodeAt(e.position)!==33)return!1;n.tagStart!==v&&g(e,"duplication of a tag property");let i=e.position,r=!1,s=!1,o="!",a=e.input.charCodeAt(++e.position);a===60?(r=!0,a=e.input.charCodeAt(++e.position)):a===33&&(s=!0,o="!!",a=e.input.charCodeAt(++e.position));let l=e.position,d;if(r){for(;a!==0&&a!==62;)a=e.input.charCodeAt(++e.position);a!==62&&g(e,"unexpected end of the stream within a verbatim tag"),d=e.input.slice(l,e.position),e.position++}else{for(;a!==0&&!D(a)&&!(t&&se(a));)a===33&&(s?g(e,"tag suffix cannot contain exclamation marks"):(o=e.input.slice(l-1,e.position+1),Ui.test(o)||g(e,"named tag handle cannot contain such characters"),s=!0,l=e.position+1)),a=e.input.charCodeAt(++e.position);d=e.input.slice(l,e.position),lo.test(d)&&g(e,"tag suffix cannot contain flow indicator characters")}return d&&!(r?co.test(d):uo.test(d))&&g(e,`tag name cannot contain such characters: ${d}`),!r&&o!=="!"&&o!=="!!"&&!Mi.call(e.tagHandlers,o)&&g(e,`undeclared tag handle "${o}"`),n.tagStart=i,n.tagEnd=e.position,!0}function xo(e,n){if(e.input.charCodeAt(e.position)!==38)return!1;n.anchorStart!==v&&g(e,"duplication of an anchor property"),e.position++;let t=e.position;for(;e.input.charCodeAt(e.position)!==0&&!D(e.input.charCodeAt(e.position))&&!se(e.input.charCodeAt(e.position));)e.position++;return e.position===t&&g(e,"name of an anchor node must contain at least one character"),n.anchorStart=t,n.anchorEnd=e.position,!0}function vo(e,n){if(e.input.charCodeAt(e.position)!==42)return!1;(n.anchorStart!==v||n.tagStart!==v)&&g(e,"alias node should not have any properties"),e.position++;let t=e.position;for(;e.input.charCodeAt(e.position)!==0&&!D(e.input.charCodeAt(e.position))&&!se(e.input.charCodeAt(e.position));)e.position++;return e.position===t&&g(e,"name of an alias node must contain at least one character"),fo(e,t,e.position),!0}function en(e,n){T(e,!1),e.lineIndent<n&&g(e,"deficient indentation")}function wo(e,n,t){if(e.input.charCodeAt(e.position)!==39)return!1;e.position++;let i=e.position,r=!0;for(;e.input.charCodeAt(e.position)!==0;){let s=e.input.charCodeAt(e.position);if(s===39){if(e.input.charCodeAt(e.position+1)===39){r=!1,e.position+=2;continue}let o=e.position;return e.position++,be(e,i,o,t.anchorStart,t.anchorEnd,t.tagStart,t.tagEnd,y.SINGLE_QUOTED,O.CLIP,-1,r),!0}$(s)?(r=!1,en(e,n)):e.position===e.lineStart&&ye(e)?g(e,"unexpected end of the document within a single quoted scalar"):s!==9&&s<32?g(e,"expected valid JSON character"):e.position++}g(e,"unexpected end of the stream within a single quoted scalar")}function So(e,n,t){if(e.input.charCodeAt(e.position)!==34)return!1;e.position++;let i=e.position,r=!0;for(;e.input.charCodeAt(e.position)!==0;){let s=e.input.charCodeAt(e.position);if(s===34){let o=e.position;return e.position++,be(e,i,o,t.anchorStart,t.anchorEnd,t.tagStart,t.tagEnd,y.DOUBLE_QUOTED,O.CLIP,-1,r),!0}if(s===92){r=!1;let o=e.input.charCodeAt(++e.position);if($(o))en(e,n);else if(yo(o))e.position++;else{let a=_o(o);for(a===0&&g(e,"unknown escape sequence");a-- >0;)e.position++,go(e.input.charCodeAt(e.position))<0&&g(e,"expected hexadecimal character");e.position++}}else $(s)?(r=!1,en(e,n)):e.position===e.lineStart&&ye(e)?g(e,"unexpected end of the document within a double quoted scalar"):s!==9&&s<32?g(e,"expected valid JSON character"):e.position++}g(e,"unexpected end of the stream within a double quoted scalar")}function Ao(e,n,t){let i=e.input.charCodeAt(e.position),r=O.CLIP,s=-1,o=!1;if(i!==124&&i!==62)return!1;let a=i===124?y.LITERAL_BLOCK:y.FOLDED_BLOCK;for(e.position++;e.input.charCodeAt(e.position)!==0;){let m=e.input.charCodeAt(e.position),_=mo(m);if(m===43||m===45)r!==O.CLIP&&g(e,"repeat of a chomping mode identifier"),r=m===43?O.KEEP:O.STRIP,e.position++;else if(_>=0)_===0&&g(e,"bad explicit indentation width of a block scalar; it cannot be less than one"),o&&g(e,"repeat of an indentation width identifier"),s=n+_-1,o=!0,e.position++;else break}let l=!1;for(;re(e.input.charCodeAt(e.position));)l=!0,e.position++;l&&e.input.charCodeAt(e.position)===35&&wi(e),$(e.input.charCodeAt(e.position))?at(e):e.input.charCodeAt(e.position)!==0&&g(e,"a line break is expected");let d=o?s:-1,c=0,u=e.position,p=e.position;for(;e.input.charCodeAt(e.position)!==0;){let m=e.position,_=0;for(;e.input.charCodeAt(m+_)===32;)_++;let b=e.input.charCodeAt(m+_);if(b===0){d>=0?_>d&&(p=m+_):_>0&&(p=m+_);break}if(pn(e))break;if(!o&&d===-1&&$(b)&&(c=Math.max(c,_)),!o&&d===-1&&!$(b)&&(b===9&&_<n&&(e.position=m+_,g(e,"tab characters must not be used in indentation")),_<c&&(e.position=m+_,g(e,"bad indentation of a mapping entry"))),d===-1&&b!==0&&!$(b)&&_<n){e.lineIndent=_,e.position=m+_;break}!o&&b!==0&&!$(b)&&d===-1&&(d=_);let S=d===-1?n+1:d;if(b!==0&&!$(b)&&_<S){e.lineIndent=_,e.position=m+_;break}wi(e),p=e.position,$(e.input.charCodeAt(e.position))&&(at(e),p=e.position)}return ji(e,u,p),be(e,u,p,t.anchorStart,t.anchorEnd,t.tagStart,t.tagEnd,a,r,d),!0}function $o(e,n){let t=e.input.charCodeAt(e.position),i=n===_e;if(t===0||D(t)||t===35||t===38||t===42||t===33||t===124||t===62||t===39||t===34||t===37||t===64||t===96||i&&se(t))return!1;if(t===63||t===45){let r=e.input.charCodeAt(e.position+1);if(B(r)||i&&se(r))return!1}return!0}function ko(e,n,t,i){if(!$o(e,t))return!1;let r=e.position,s=e.position,o=e.input.charCodeAt(e.position),a=t===_e,l=!1;for(;o!==0&&!pn(e);){if(o===58){let d=e.input.charCodeAt(e.position+1);if(B(d)||a&&se(d))break}else if(o===35){if(D(e.input.charCodeAt(e.position-1)))break}else{if(a&&se(o))break;if($(o)){let d=e.position,c=e.line,u=e.lineStart,p=e.lineIndent;if(T(e,!1),e.lineIndent>=n){l=!0,o=e.input.charCodeAt(e.position);continue}e.position=d,e.line=c,e.lineStart=u,e.lineIndent=p;break}}re(o)||(s=e.position+1),o=e.input.charCodeAt(++e.position)}return s===r?!1:(ji(e,r,s),be(e,r,s,i.anchorStart,i.anchorEnd,i.tagStart,i.tagEnd,y.PLAIN,O.CLIP,-1,!l),!0)}function Oe(e,n){let t=e.line;T(e,!0),(e.line>t&&e.lineIndent<n||e.firstTabInLine!==-1&&e.lineIndent<n)&&g(e,"deficient indentation")}function Eo(e,n,t){let i=e.input.charCodeAt(e.position),r=i===123,s=e.position,o=!0;if(i!==91&&i!==123)return!1;let a=r?125:93;for(r?Zt(e,s,t.anchorStart,t.anchorEnd,t.tagStart,t.tagEnd,L.FLOW):Hi(e,s,t.anchorStart,t.anchorEnd,t.tagStart,t.tagEnd,L.FLOW),e.position++;e.input.charCodeAt(e.position)!==0;){Oe(e,n);let l=e.input.charCodeAt(e.position);if(l===a)return e.position++,me(e),!0;o?l===44&&g(e,"expected the node content, but found ','"):g(e,"missed comma between flow collection entries");let d=!1,c=!1;l===63&&D(e.input.charCodeAt(e.position+1))&&(d=c=!0,e.position+=1,Oe(e,n));let u=e.line,p=ge(e),m=ie(e,n,_e,!1,!0);Oe(e,n),l=e.input.charCodeAt(e.position),(r||c||e.line===u)&&l===58?(d=!0,e.position++,Oe(e,n),r||xi(e,p),m||C(e),ie(e,n,_e,!1,!0)||C(e),Oe(e,n),r||me(e)):r&&d?(m||C(e),C(e)):r?C(e):d&&(xi(e,p),m||C(e),C(e),me(e)),l=e.input.charCodeAt(e.position),l===44?(o=!0,e.position++):o=!1}g(e,"unexpected end of the stream within a flow collection")}function Si(e,n,t){if(e.firstTabInLine!==-1||e.input.charCodeAt(e.position)!==45||!B(e.input.charCodeAt(e.position+1)))return!1;for(Hi(e,e.position,t.anchorStart,t.anchorEnd,t.tagStart,t.tagEnd,L.BLOCK);e.input.charCodeAt(e.position)===45&&B(e.input.charCodeAt(e.position+1));){e.firstTabInLine!==-1&&(e.position=e.firstTabInLine,g(e,"tab characters must not be used in indentation"));let i=e.line;e.position++;let r=T(e,!0)>0;if(e.firstTabInLine!==-1&&e.input.charCodeAt(e.position)===45&&B(e.input.charCodeAt(e.position+1))&&g(e,"bad indentation of a sequence entry"),r&&e.lineIndent<=n?C(e):ie(e,n,zi,!1,!0),T(e,!0),e.lineIndent<n||e.position>=e.length)break;e.lineIndent>n&&g(e,"bad indentation of a sequence entry"),e.line===i&&e.input.charCodeAt(e.position)===45&&B(e.input.charCodeAt(e.position+1))&&g(e,"bad indentation of a sequence entry")}return me(e),!0}function Yt(e,n,t,i){let r=!1,s=!1,o=!1,a=!1;if(e.firstTabInLine!==-1)return!1;let l=e.input.charCodeAt(e.position);for(;l!==0;){!r&&e.firstTabInLine!==-1&&(e.position=e.firstTabInLine,g(e,"tab characters must not be used in indentation"));let d=e.input.charCodeAt(e.position+1),c=e.line;if((l===63||l===58)&&B(d))o||(Zt(e,e.position,i.anchorStart,i.anchorEnd,i.tagStart,i.tagEnd,L.BLOCK),o=!0),l===63?(r&&C(e),s=!0,r=!0):(r||(C(e),s=!0),r=!1),e.position+=1,a=!0;else{r&&(C(e),r=!1);let u=ge(e);if(!ie(e,t,Jt,!1,!0))break;if(e.line===c){for(l=e.input.charCodeAt(e.position);re(l);)l=e.input.charCodeAt(++e.position);if(l===58){if(l=e.input.charCodeAt(++e.position),B(l)||g(e,"a whitespace character is expected after the key-value separator within a block mapping"),!o){for(ne(e,u),Zt(e,u.position,i.anchorStart,i.anchorEnd,i.tagStart,i.tagEnd,L.BLOCK),o=!0,ie(e,t,Jt,!1,!0),l=e.input.charCodeAt(e.position);re(l);)l=e.input.charCodeAt(++e.position);e.position++}s=!0,r=!1,a=!1}else if(s)g(e,"expected ':' after a mapping key");else return i.anchorStart!==v||i.tagStart!==v?(ne(e,u),!1):!0}else if(s)g(e,"can not read a block mapping entry; a multiline key may not be an implicit key");else return i.anchorStart!==v||i.tagStart!==v?(ne(e,u),!1):!0}if(ie(e,n,ot,!0,a)&&(a=!1),r||a&&(C(e),a=!1),T(e,!0),l=e.input.charCodeAt(e.position),(e.line===c||e.lineIndent>n)&&l!==0)g(e,"bad indentation of a mapping entry");else if(e.lineIndent<n)break}return s?(r&&C(e),o&&me(e),!0):!1}function ie(e,n,t,i,r,s=!0){e.depth>=e.maxDepth&&g(e,`nesting exceeded maxDepth (${e.maxDepth})`),e.depth++;let o=1,a=!1,l=!1,d=null,c=vi(),u=t===ot||t===zi,p=u,m=u;if(i&&T(e,!0)&&(a=!0,e.lineIndent>n?o=1:e.lineIndent===n?o=0:o=-1),o===1)for(;;){let _=e.input.charCodeAt(e.position),b=ge(e);if(a&&o!==1&&(_===33||_===38))break;if(a&&m&&(c.tagStart!==v||c.anchorStart!==v)&&(_===33||_===38)){let S=ge(e),F=n+1;if(Yt(e,e.position-e.lineStart,F,c)&&e.events[S.eventsLength]?.type===w.MAPPING)return e.depth--,!0;ne(e,S)}if(a&&(_===33&&c.tagStart!==v||_===38&&c.anchorStart!==v)||!bo(e,c,t===_e)&&!xo(e,c))break;d===null&&(d=b),T(e,!0)?(a=!0,p=m,e.lineIndent>n?o=1:e.lineIndent===n?o=0:o=-1):p=!1}if(p&&(p=a||r),o===1||t===ot){let _=t===_e||t===Jt?n:n+1,b=e.position-e.lineStart;if(o===1)if(p&&(Si(e,b,c)||Yt(e,b,_,c))||Eo(e,_,c))l=!0;else{let S=e.input.charCodeAt(e.position);if(d!==null&&s&&m&&!p&&S!==124&&S!==62){let F=ge(e),oe=d.position-d.lineStart;ne(e,d),Yt(e,oe,_,vi())&&e.events[F.eventsLength]?.type===w.MAPPING?l=!0:ne(e,F)}!l&&(u&&Ao(e,_,c)||wo(e,_,c)||So(e,_,c)||vo(e,c)||ko(e,_,t,c))&&(l=!0)}else o===0&&(l=p&&Si(e,b,c))}return u=u&&!l,!l&&(c.anchorStart!==v||c.tagStart!==v||u)&&(be(e,v,v,c.anchorStart,c.anchorEnd,c.tagStart,c.tagEnd,y.PLAIN),l=!0),e.depth--,l||c.anchorStart!==v||c.tagStart!==v}function To(e){if(e.lineIndent>0||e.input.charCodeAt(e.position)!==37)return!1;e.position++;let n=e.position;for(;e.input.charCodeAt(e.position)!==0&&!D(e.input.charCodeAt(e.position));)e.position++;let t=e.input.slice(n,e.position),i=[];for(t.length===0&&g(e,"directive name must not be less than one character in length");e.input.charCodeAt(e.position)!==0&&!$(e.input.charCodeAt(e.position));){for(;re(e.input.charCodeAt(e.position));)e.position++;if(e.input.charCodeAt(e.position)===35||$(e.input.charCodeAt(e.position))||e.input.charCodeAt(e.position)===0)break;let r=e.position;for(;e.input.charCodeAt(e.position)!==0&&!D(e.input.charCodeAt(e.position));)e.position++;i.push(e.input.slice(r,e.position))}if($(e.input.charCodeAt(e.position))&&at(e),t==="YAML"){e.directives.some(s=>s.kind==="yaml")&&g(e,"duplication of %YAML directive"),i.length!==1&&g(e,"YAML directive accepts exactly one argument");let r=/^([0-9]+)\.([0-9]+)$/.exec(i[0]);r===null&&g(e,"ill-formed argument of the YAML directive"),parseInt(r[1],10)!==1&&g(e,"unacceptable YAML version of the document"),e.directives.push({kind:"yaml",version:i[0]})}else if(t==="TAG"){i.length!==2&&g(e,"TAG directive accepts exactly two arguments");let[r,s]=i;Ui.test(r)||g(e,"ill-formed tag handle (first argument) of the TAG directive"),Mi.call(e.tagHandlers,r)&&g(e,`there is a previously declared suffix for "${r}" tag handle`),po.test(s)||g(e,"ill-formed tag prefix (second argument) of the TAG directive"),e.tagHandlers[r]=s,e.directives.push({kind:"tag",handle:r,prefix:s})}return!0}function Io(e){e.directives=[],e.tagHandlers=Object.create(null);let n=!1;for(T(e,!0);To(e);)n=!0,T(e,!0);let t=!1,i=!1,r=!0;if(e.lineIndent===0&&e.input.charCodeAt(e.position)===45&&e.input.charCodeAt(e.position+1)===45&&e.input.charCodeAt(e.position+2)===45&&B(e.input.charCodeAt(e.position+3))){t=!0;let a=e.line;e.position+=3,T(e,!0),r=e.line>a}else n&&g(e,"directives end mark is expected");let s=e.events.length;if(!t&&e.position===e.lineStart&&e.input.charCodeAt(e.position)===46&&ye(e)){e.position+=3,T(e,!0);return}if(ho(e,t,!1),ie(e,e.lineIndent-1,ot,!1,r,r)||C(e),T(e,!0),e.position===e.lineStart&&ye(e)&&(i=e.input.charCodeAt(e.position)===46,i)){let a=e.line;e.position+=3,T(e,!0),e.line===a&&e.position<e.length&&g(e,"end of the stream or a document separator is expected")}let o=e.events[s];o?.type===w.DOCUMENT&&(o.explicitEnd=i),me(e),!i&&e.position<e.length&&!pn(e)&&g(e,"end of the stream or a document separator is expected")}function Co(e,n){let t=e.length,i={...un,...n,input:`${e}\0`,length:t,position:0,line:0,lineStart:0,lineIndent:0,firstTabInLine:-1,depth:0,directives:[],tagHandlers:Object.create(null),events:[]},r=e.indexOf("\0");for(r!==-1&&G.throwAt(e,r,"null byte is not allowed in input",i.filename);i.position<i.length&&(Ki(i),T(i,!0),!(i.position>=i.length));){let s=i.position;Io(i),i.position===s&&g(i,"can not read a document")}return i.events}var No={...un,...dn};function Lo(e,n={}){let t={...No,...n},i=String(e),r=Object.keys(un),s=Object.keys(dn);return oo(Co(i,Qt(t,r)),{...Qt(t,s),source:i})}function Gi(e,n){let t=Lo(e,n);if(t.length===0)throw new G("expected a document, but the input is empty");if(t.length===1)return t[0];throw new G("expected a single document in the stream, but found more")}var te=Symbol("INVALID");function Oo(e){let n=new Set([e.defaultScalarTag,e.defaultSequenceTag,e.defaultMappingTag].filter(s=>s!==void 0)),t=e.implicitScalarTags,i=e.tags.filter(s=>!(s.nodeKind==="scalar"&&s.implicit)&&!n.has(s)),r=e.tags.filter(s=>n.has(s));return[...t.map(s=>({tag:s,implicitTag:!0})),...i.map(s=>({tag:s,implicitTag:!1})),...r.map(s=>({tag:s,implicitTag:!0}))]}function Po(e,n){for(let t=0,i=e.representTypes.length;t<i;t+=1){let{tag:r,implicitTag:s}=e.representTypes[t];if(r.identify(n)){let o;return r.matchByTagPrefix?o=r.representTagName(n):o=r.tagName,{tag:r,tagName:o,implicitTag:s}}}return null}function Re(e,n){if(!e.noRefs&&n!==null&&typeof n=="object"){let d=e.refs.get(n);if(d)return d.anchor===void 0&&(d.anchor=`ref_${e.refCounter++}`),{kind:"alias",anchor:d.anchor}}let t=Po(e,n);if(!t){if(n===void 0||e.skipInvalid)return te;throw new G(`unacceptable kind of an object to dump ${Object.prototype.toString.call(n)}`)}let{tag:i,tagName:r,implicitTag:s}=t,o=s?r:Ri(r);if(i.nodeKind==="scalar")return{kind:"scalar",tag:o,tagged:!s,style:y.PLAIN,value:i.represent(n)};if(i.nodeKind==="sequence"){let d=i.represent(n),c={kind:"sequence",tag:o,tagged:!s,style:L.BLOCK,items:[]};e.noRefs||e.refs.set(n,c);for(let u=0,p=d.length;u<p;u+=1){let m=Re(e,d[u]);m===te&&d[u]===void 0&&(m=Re(e,null)),m!==te&&c.items.push(m)}return c}let a=i.represent(n),l={kind:"mapping",tag:o,tagged:!s,style:L.BLOCK,items:[]};e.noRefs||e.refs.set(n,l);for(let[d,c]of a){let u=Re(e,d);if(u===te)continue;let p=Re(e,c);p!==te&&l.items.push({key:u,value:p})}return l}function Ro(e,n,t={}){let i=Re({representTypes:Oo(n),noRefs:t.noRefs??!1,skipInvalid:t.skipInvalid??!1,refs:new Map,refCounter:0},e);return[{contents:i===te?null:i,directives:[]}]}var Fo=Symbol("visit:break"),qi=Symbol("visit:skip");function rt(e,n,t){let i=n(e,t);if(i===Fo)return!0;if(i===qi)return!1;let r=t.depth+1;switch(e.kind){case"sequence":for(let s of e.items)if(rt(s,n,{depth:r,parent:e,isKey:!1}))return!0;break;case"mapping":for(let{key:s,value:o}of e.items)if(rt(s,n,{depth:r,parent:e,isKey:!0})||rt(o,n,{depth:r,parent:e,isKey:!1}))return!0;break}return!1}function Ai(e,n){for(let t of e)if(t.contents&&rt(t.contents,n,{depth:0,parent:null,isKey:!1}))return}function pt(e,n){return(e&1<<n)!==0}var $i={applyQuoteFlowKeysOption:Do,doubleQuoteForInvisibles:Mo,doubleQuoteWhitespaceOnly:zo,applyForceQuotesOption:Uo,tryLongOrMultilineAsBlock:Bo,quoteInvalidPlain:Ho,fallbackToDoubleQuoted:Ko};function Yi(e){return e.presenterOptions.quoteStyle==="single"&&pt(e.allowedStylesMask,y.SINGLE_QUOTED)?y.SINGLE_QUOTED:y.DOUBLE_QUOTED}function Do(e){e.presenterOptions.quoteFlowKeys&&(!e.isKey||!e.flowOnly||e.style!==y.PLAIN||(e.style=y.DOUBLE_QUOTED))}function Mo(e){e.style===y.PLAIN&&/[\t\x7F-\xA0\u2028\u2029\uFEFF\uFFFE\uFFFF]/.test(e.node.value)&&(e.style=y.DOUBLE_QUOTED)}function zo(e){e.style===y.PLAIN&&/^\s+$/.test(e.node.value)&&(e.style=y.DOUBLE_QUOTED)}function Uo(e){e.presenterOptions.forceQuotes&&(e.isKey||e.style!==y.PLAIN||e.node.tag===e.presenterOptions.schema.defaultScalarTag.tagName&&(e.style=e.node.value.includes(`
`)?y.DOUBLE_QUOTED:Yi(e)))}function Bo(e){if(e.style!==y.PLAIN||e.isKey)return;let n=e.node.value,t=n.indexOf(`
`)!==-1;if(!pt(e.allowedStylesMask,y.LITERAL_BLOCK)){t&&(e.style=y.DOUBLE_QUOTED);return}let i=e.presenterOptions.lineWidth;if(i===-1){t&&(e.style=y.LITERAL_BLOCK);return}let r=Math.max(Math.min(i,40),i-e.shiftOfContent),s=0,o=!1;for(;s<=n.length;){let a=n.length,l=n.indexOf(`
`,s);l!==-1&&(a=l);let d=n.slice(s,a);if(d.length>r&&d[0]!==" "&&/ [^ \t]/.test(d)&&(o=!0),l===-1)break;s=l+1}o?e.style=y.FOLDED_BLOCK:t&&(e.style=y.LITERAL_BLOCK)}function Ho(e){e.style===y.PLAIN&&!pt(e.allowedStylesMask,y.PLAIN)&&(e.style=Yi(e))}function Ko(e){pt(e.allowedStylesMask,e.style)||(e.style=y.DOUBLE_QUOTED)}function Pe(e,n){return e|1<<n}var jo="[\\x09\\x0A\\x0D\\x20-\\x7E\\x85\\xA0-\\uD7FF\\uE000-\\uFFFD\\u{10000}-\\u{10FFFF}]",Go="[\\n\\r]",qo="\\uFEFF",hn="[ \\t]",Wi=`(?:(?!(?:${Go}|${qo}))${jo})`,ht=`(?:(?!${hn})${Wi})`,Vi="[\\x09\\x20-\\uD7FF\\uE000-\\uFFFF\\u{10000}-\\u{10FFFF}]",Qi="[-?:,\\[\\]{}#&*!|>'\"%@`]",Yo="[,\\[\\]{}]",tn=ht,nn=`(?:(?!${Yo})${ht})`,Wo=`(?:(?:(?!${Qi})${ht})|[?:-](?=${tn}))`,Vo=`(?:(?:(?!${Qi})${ht})|[?:-](?=${nn}))`,Ji=`(?:(?:(?![:#])${tn})|:(?=${tn}))#*`,Xi=`(?:(?:(?![:#])${nn})|:(?=${nn}))#*`,Zi=`(?:${hn}*${Ji})*`,er=`(?:${hn}*${Xi})*`,tr=`${Wo}#*${Zi}`,nr=`${Vo}#*${er}`,Qo=tr,Jo=nr,Xo=`\\n+${Ji}${Zi}`,Zo=`\\n+${Xi}${er}`,ea=`${tr}(?:${Xo})*`,ta=`${nr}(?:${Zo})*`,na=new RegExp(`^(?:${ea})$`,"u"),ia=new RegExp(`^(?:${ta})$`,"u"),ra=new RegExp(`^(?:${Qo})$`,"u"),sa=new RegExp(`^(?:${Jo})$`,"u"),oa=new RegExp(`^(?:${Vi})*$`,"u"),aa=new RegExp(`^(?:${Vi}|\\n)*$`,"u"),la=new RegExp(`^(?:${Wi}|\\n)*$`,"u"),ca=/^(?:---|\.\.\.)(?=$|[ \t\n\r])/,fn=/^(?:---|\.\.\.)(?=$|[ \t\n\r])/m;function da(e){let n=e.node.value;if(n!==""){if(!(e.isKey?e.flowOnly?sa:ra:e.flowOnly?ia:na).test(n)||e.shiftOfFirstLine===0&&ca.test(n))return!1;if(e.shiftOfContent===0){let i=n.indexOf(`
`);if(i!==-1){let r=n.slice(i+1);if(fn.test(r))return!1}}}let t=e.presenterOptions.schema.resolveImplicitScalarTag(n).tag.tagName;return!(!e.node.tagged&&t!==e.node.tag||!e.node.tagged&&n==="="&&t===e.presenterOptions.schema.defaultScalarTag.tagName)}function ua(e){let n=e.node.value;if(!(e.isKey?oa:aa).test(n)||/[ \t]\n|\n[ \t]/.test(n))return!1;if(!e.isKey&&e.shiftOfContent===0){let t=n.indexOf(`
`);if(t!==-1&&fn.test(n.slice(t+1)))return!1}return!0}function pa(e){if(e.flowOnly||!la.test(e.node.value))return!1;let n=e.shiftOfContent-e.shiftOfParent;return!(n<1||n>9&&/^\n* /.test(e.node.value)||e.shiftOfContent===0&&fn.test(e.node.value))}function ha(e){let n=Pe(0,y.DOUBLE_QUOTED);da(e)&&(n=Pe(n,y.PLAIN)),ua(e)&&(n=Pe(n,y.SINGLE_QUOTED)),pa(e)&&(n=Pe(Pe(n,y.LITERAL_BLOCK),y.FOLDED_BLOCK)),e.allowedStylesMask=n}function fa(e){switch(e.style){case y.PLAIN:return ma(e);case y.SINGLE_QUOTED:return ga(e);case y.LITERAL_BLOCK:return _a(e);case y.FOLDED_BLOCK:return ya(e);case y.DOUBLE_QUOTED:return ba(e)}}function ma(e){return ir(e.node.value,e.shiftOfContent)}function ga(e){return`'${ir(e.node.value,e.shiftOfContent).replace(/'/g,"''")}'`}function _a(e){let n=e.node.value;return"|"+sr(n,e.shiftOfParent,e.shiftOfContent)+or(rr(n,e.shiftOfContent))}function ya(e){let n=e.node.value,t=e.presenterOptions.lineWidth,i=1/0;return t!==-1&&(i=Math.max(Math.min(t,40),t-e.shiftOfContent)),">"+sr(n,e.shiftOfParent,e.shiftOfContent)+or(rr(va(n,i),e.shiftOfContent))}function ba(e){return`"${Aa(e.node.value)}"`}function ir(e,n){let t=e.indexOf(`
`);if(t===-1)return e;let i=" ".repeat(n),r=e.slice(0,t),s=/(\n+)([^\n]*)/g;s.lastIndex=t;let o;for(;o=s.exec(e);){let a=o[1].length,l=o[2];r+=`
`.repeat(a+1)+i+l}return r}function rr(e,n){let t=" ".repeat(n),i=0,r="",s=e.length;for(;i<s;){let o,a=e.indexOf(`
`,i);a===-1?(o=e.slice(i),i=s):(o=e.slice(i,a+1),i=a+1),o.length&&o!==`
`&&(r+=t),r+=o}return r}function xa(e){return/^\n* /.test(e)}function sr(e,n,t){let i=xa(e)?String(t-n):"",r=e[e.length-1]===`
`;return`${i}${r&&(e[e.length-2]===`
`||e===`
`)?"+":r?"":"-"}
`}function or(e){return e[e.length-1]===`
`?e.slice(0,-1):e}function rn(e){return e===" "||e==="	"}function ki(e,n){if(e===""||rn(e[0]))return e;let t=/ [^ \t]/g,i,r=0,s,o=0,a=0,l="";for(;i=t.exec(e);)a=i.index,a-r>n&&(s=o>r?o:a,l+=`
${e.slice(r,s)}`,r=s+1),o=a;return l+=`
`,e.length-r>n&&o>r?l+=`${e.slice(r,o)}
${e.slice(o+1)}`:l+=e.slice(r),l.slice(1)}function va(e,n){let t=/(\n+)([^\n]*)/g,i=e.indexOf(`
`);i===-1&&(i=e.length),t.lastIndex=i;let r=ki(e.slice(0,i),n),s=e[0]===`
`||rn(e[0]),o,a;for(;a=t.exec(e);){let l=a[1],d=a[2];o=d!==""&&rn(d[0]),r+=l+(!s&&!o&&d!==""?`
`:"")+ki(d,n),s=o}return r}var wa=/["\\\x00-\x1F\x7F-\xA0\u2028\u2029\uD800-\uDFFF\uFEFF\uFFFE\uFFFF]/gu;function Sa(e){switch(e){case"\0":return"\\0";case"\x07":return"\\a";case"\b":return"\\b";case"	":return"\\t";case`
`:return"\\n";case"\v":return"\\v";case"\f":return"\\f";case"\r":return"\\r";case"\x1B":return"\\e";case'"':return'\\"';case"\\":return"\\\\";case"\x85":return"\\N";case"\xA0":return"\\_";case"\u2028":return"\\L";case"\u2029":return"\\P"}let n=e.charCodeAt(0),t=n.toString(16).toUpperCase();return n<=255?`\\x${"0".repeat(2-t.length)}${t}`:`\\u${"0".repeat(4-t.length)}${t}`}function Aa(e){return e.replace(wa,Sa)}var lt=10,mn={indent:2,seqNoIndent:!1,seqInlineFirst:!0,lineWidth:80,flowBracketPadding:!1,flowSkipCommaSpace:!1,flowSkipColonSpace:!1,quoteFlowKeys:!1,quoteStyle:"single",forceQuotes:!1,scalarStyleRules:Object.keys($i).map(e=>Reflect.get($i,e)),tagBeforeAnchor:!1};function $a(e){return e.tagged?e.tag:Ri(e.tag)}function ka(e){let n={...mn,...e};return n.flowSkipColonSpace&&(n.quoteFlowKeys=!0),{...n,defaultScalarTagName:n.schema.defaultScalarTag.tagName,openEnded:!1}}function sn(e,n){return`
${" ".repeat(e.indent*n)}`}function Ea(e,n,t,i,r,s){return{node:n,parent:t,level:i,isKey:r,flowOnly:s,shiftOfParent:i===0?-1:e.indent*(i-1),shiftOfContent:e.indent*Math.max(1,i),shiftOfFirstLine:i===0?0:e.indent*i,presenterOptions:e,allowedStylesMask:0,style:n.style}}function Ta(e,n,t){let i="";for(let s=0,o=t.items.length;s<o;s+=1){let a=H(e,n,t.items[s],t,{}).text;s>0&&(i+=`,${e.flowSkipCommaSpace?"":" "}`),i+=a}let r=e.flowBracketPadding&&t.items.length>0?" ":"";return`[${r}${i}${r}]`}function Ei(e,n,t,i){let r="";for(let s=0,o=t.items.length;s<o;s+=1){let a=H(e,n+1,t.items[s],t,{block:!0,compact:e.seqInlineFirst,isblockseq:!0}).text;(!i||r!=="")&&(r+=sn(e,n)),a===""||lt===a.charCodeAt(0)?r+="-":r+="- ",r+=a}return r}function Ia(e,n,t){let i="";for(let{key:s,value:o}of t.items){let a="";i!==""&&(a+=`,${e.flowSkipCommaSpace?"":" "}`);let l=H(e,n,s,t,{iskey:!0}),d=l.text,c=H(e,n,o,t,{}).text,u=e.flowSkipColonSpace||c===""?"":" ",p=s.kind==="scalar"&&l.noBody&&(s.tagged||s.anchor!==void 0),m=s.kind==="alias"||p?" ":"";a+=`${d}${m}:${u}${c}`,i+=a}let r=e.flowBracketPadding&&i!==""?" ":"";return`{${r}${i}${r}}`}function Ca(e,n,t,i){let r="";for(let s=0,o=t.items.length;s<o;s+=1){let a="";(!i||r!=="")&&(a+=sn(e,n));let{key:l,value:d}=t.items[s],c=(l.kind==="mapping"||l.kind==="sequence")&&l.style===L.BLOCK&&l.items.length!==0||l.kind==="scalar"&&(l.style===y.LITERAL_BLOCK||l.style===y.FOLDED_BLOCK),u=c?H(e,n+1,l,t,{block:!0,compact:!0,isblockseq:!on(e,l,n+1)}):H(e,n+1,l,t,{block:!0,compact:!0,iskey:!0}),p=u.text,m=l.kind==="scalar"&&l.value.indexOf(`
`)!==-1,_=p.length>1024&&/^[\s\S]{1025}/u.test(p),b=c||m||_;b&&(p&&lt===p.charCodeAt(0)?a+="?":a+="? "),a+=p,b&&(a+=sn(e,n));let S=H(e,n+1,d,t,{block:!0,compact:b,isblockseq:b&&!on(e,d,n+1)}).text,F=l.kind==="scalar"&&u.noBody&&(l.tagged||l.anchor!==void 0),oe=!b&&(l.kind==="alias"||F)?" ":"";S===""||lt===S.charCodeAt(0)?a+=`${oe}:`:a+=`${oe}: `,a+=S,r+=a}return r}function on(e,n,t){return n.kind==="alias"?!0:n.tagged||n.anchor!==void 0||e.indent<2&&t>0}function H(e,n,t,i,r){if(t.kind==="alias")return e.openEnded=!1,{text:`*${t.anchor}`,noBody:!1};let{block:s=!1,iskey:o=!1,isblockseq:a=!1}=r,l=r.compact??!1,d=t.anchor!==void 0;on(e,t,n)&&(l=!1);let c,u=t.tagged,p=s&&(t.kind==="mapping"||t.kind==="sequence")&&t.style===L.BLOCK&&t.items.length!==0;if(t.kind==="mapping")p?c=Ca(e,n,t,l):c=Ia(e,n,t);else if(t.kind==="sequence")p?e.seqNoIndent&&!a&&n>0?c=Ei(e,n-1,t,l):c=Ei(e,n,t,l):c=Ta(e,n,t);else{let b=Ea(e,t,i,n,o,!s);ha(b);for(let S of e.scalarStyleRules)S(b);c=fa(b),e.openEnded=(b.style===y.LITERAL_BLOCK||b.style===y.FOLDED_BLOCK)&&(t.value===`
`||t.value.endsWith(`

`)),u=t.tagged||c===""&&b.flowOnly&&i?.kind==="sequence"&&!d||b.style!==y.PLAIN&&t.tag!==e.defaultScalarTagName}(t.kind==="mapping"||t.kind==="sequence")&&!p&&(e.openEnded=!1),p&&l&&n>0&&e.indent>2&&(c=`${" ".repeat(e.indent-2)}${c}`);let m=c==="",_=c;if(u||d){let b=[],S=u?$a(t):null,F=d?`&${t.anchor}`:null;e.tagBeforeAnchor?(S!==null&&b.push(S),F!==null&&b.push(F)):(F!==null&&b.push(F),S!==null&&b.push(S));let oe=c===""||c.charCodeAt(0)===lt?"":" ";_=`${b.join(" ")}${oe}${c}`}return{text:_,noBody:m}}function Na(e){return(e.kind==="sequence"||e.kind==="mapping")&&e.style===L.BLOCK&&e.items.length!==0&&!e.tagged&&e.anchor===void 0}function La(e){let n="";for(let t of e.directives){if(t.kind==="yaml"){n+=`%YAML ${t.version}
`;continue}let{handle:i,prefix:r}=t;n+=`%TAG ${i} ${r}
`}return n}function Oa(e,n){let t=ka(n),i="",r=!1;for(let s=0;s<e.length;s+=1){let o=e[s];t.openEnded=!1;let a=La(o),l=a!=="",d=o.explicitStart||l||s>0&&!r;if(i+=a,o.contents===null)d&&(i+=`---
`);else if(d){let c=H(t,0,o.contents,null,{block:!0,compact:!0}).text,u=c===""?"":l||Na(o.contents)?`
`:" ";i+=`---${u}${c}
`}else i+=H(t,0,o.contents,null,{block:!0,compact:!0}).text+`
`;r=o.explicitEnd||t.openEnded,r&&(i+=`...
`)}return i}var Pa={...mn,schema:Ks,skipInvalid:!1,noRefs:!1,flowLevel:-1,sortKeys:!1,transform:()=>{}};function Ra(e,n){let t=String(e),i=String(n);return t<i?-1:t>i?1:0}function ar(e,n={}){let t={...Pa,...n},i=Ro(e,t.schema,{noRefs:t.noRefs,skipInvalid:t.skipInvalid});if(t.flowLevel>=0&&Ai(i,(r,s)=>{if(!(s.depth<t.flowLevel))return(r.kind==="sequence"||r.kind==="mapping")&&(r.style=L.FLOW),qi}),t.sortKeys){let r=t.sortKeys===!0?Ra:t.sortKeys;Ai(i,s=>{s.kind==="mapping"&&s.items.sort((o,a)=>r(o.key.kind==="scalar"?o.key.value:"",a.key.kind==="scalar"?a.key.value:""))})}return t.transform(i),Oa(i,{...Qt(t,Object.keys(mn)),schema:t.schema})}var Bl=w.DOCUMENT,Hl=w.SEQUENCE,Kl=w.MAPPING,jl=w.SCALAR,Gl=w.ALIAS,ql=w.POP,Yl=y.PLAIN,Wl=y.SINGLE_QUOTED,Vl=y.DOUBLE_QUOTED,Ql=y.LITERAL_BLOCK,Jl=y.FOLDED_BLOCK,Xl=L.BLOCK,Zl=L.FLOW,ec=O.CLIP,tc=O.STRIP,nc=O.KEEP;var Fa={emergency:"settings.priority.emergency",critical:"settings.priority.critical",warning:"settings.priority.warning",notice:"settings.priority.notice",informational:"settings.priority.informational"},Da={manual:"settings.kind.manual",state:"settings.kind.state",on_off:"settings.kind.on_off",threshold:"settings.kind.threshold",template:"settings.kind.template",alert_state:"settings.kind.alert_state",trigger:"settings.kind.trigger",event:"settings.kind.event"};function lr(e,n,t){return Object.keys(n).includes(t)?e.text(n[t]):t}function Fe(e,n){if(n===null||typeof n!="object")return String(n??"");let t=n,i=(t.days??0)*86400+(t.hours??0)*3600+(t.minutes??0)*60+(t.seconds??0)+(t.milliseconds??0)/1e3;if(i===0)return e.unit(0,"second");let r=[],s=i;for(let[o,a]of[[86400,"day"],[3600,"hour"],[60,"minute"]]){let l=Math.floor(s/o);l&&r.push([l,a]),s-=l*o}return s&&r.push([s,"second"]),e.units(r)}var De=e=>Array.isArray(e)?e.map(String):[],gn=(e,n)=>n.length?n.reduceRight((t,i)=>e.text("settings.clauses",{first:i,rest:t})):"",q=e=>String(e).replace(/\s*\n\s*/g," ").trim();function Ma(e){if(e===null||typeof e!="object")return String(e);let{trigger:n,platform:t,...i}=e,r=Object.entries(i).map(([s,o])=>`${s} ${typeof o=="string"?o:JSON.stringify(o)}`).join(", ");return`${n??t??"trigger"}${r?` (${r})`:""}`}var cr=(e,n)=>gn(e,Array.isArray(n)?n.map(Ma):[]);function za(e,n,t){let i=t?e.text("settings.target_entity"):String(n.entity_id??""),r=[];switch(n.kind){case"manual":return r.push(e.text("settings.manual")),n.user_dismissable&&r.push(e.text("settings.dismissable")),n.ends_by_itself&&r.push(n.duration?e.text("settings.ends_by_itself_after",{duration:Fe(e,n.duration)}):e.text("settings.ends_by_itself")),r;case"state":r.push(e.text("settings.state",{entity:i,state:String(n.target_state)}));break;case"template":r.push(e.text("settings.template",{template:q(n.template)}));break;case"alert_state":r.push(e.text("settings.alert_state",{alert:t?e.text("settings.target_alert"):String(n.alert??""),states:e.orList(De(n.alert_states))}));break;case"threshold":r.push(Ua(e,n,i));break;case"on_off":for(let s of["on","off"]){let o=n[`${s}_template`]?q(n[`${s}_template`]):"",a=n[`${s}_triggers`]?cr(e,n[`${s}_triggers`]):"";a&&o?r.push(e.text(`settings.turns_${s}_both`,{template:o,triggers:a})):a?r.push(e.text(`settings.turns_${s}_triggers`,{triggers:a})):o&&r.push(e.text(`settings.turns_${s}_template`,{template:o}))}break;case"trigger":r.push(e.text("settings.triggers",{triggers:cr(e,n.triggers)}));break;case"event":{let s=String(n.event_type);r.push(n.event_data&&typeof n.event_data=="object"?e.text("settings.event_with_data",{event:s,data:JSON.stringify(n.event_data)}):e.text("settings.event",{event:s}));break}}n.condition&&r.push(e.text("settings.only_while",{template:q(n.condition)}));for(let s of["delay_on","delay_off","no_data_grace"])n[s]&&r.push(e.text(`settings.${s}`,{duration:Fe(e,n[s])}));return(n.kind==="trigger"||n.kind==="event")&&r.push(n.duration?e.text("settings.stays_firing",{duration:Fe(e,n.duration)}):e.text("settings.stays_firing_default")),r}function Ua(e,n,t){let i=n.value_template?e.text("settings.template_value",{template:q(n.value_template)}):n.attribute?e.text("settings.attribute_value",{entity:t,attribute:String(n.attribute)}):t,r=q(n.maximum),s=q(n.minimum),o=n.maximum!==void 0&&n.minimum!==void 0?e.text("settings.above_or_below",{value:i,maximum:r,minimum:s}):n.minimum!==void 0?e.text("settings.below",{value:i,minimum:s}):e.text("settings.above",{value:i,maximum:r}),a=Number(n.hysteresis??0);return a?e.text("settings.hysteresis",{condition:o,hysteresis:a}):o}function Ba(e,n){if(n===null||typeof n!="object")return[];let t=n,i=[];for(let s of["labels","areas","domains","device_classes"]){let o=De(t[s]);o.length&&i.push(e.text(`settings.target_${s}`,{items:e.list(o)}))}t.pattern&&i.push(e.text("settings.target_pattern",{pattern:String(t.pattern)}));let r=De(t.exclude);return r.length&&i.push(e.text("settings.target_exclude",{items:e.list(r)})),i}function Ha(e,n){let t=n??{},i=String(t.alert??t.generator??""),r=t.generator?e.text("settings.other_generator",{name:i}):i;if(t.propagation==="acknowledge")return e.text("settings.propagates_acknowledge",{other:r});if(t.propagation==="snooze"){let s=Fe(e,t.snooze_duration);return e.text("settings.propagates_snooze",{other:r,duration:s})}return r}function Ka(e,n){let t=[],i=De(n.notifier_groups);t.push(n.notifier_groups===void 0?e.text("settings.notifies_default"):i.length?e.text("settings.notifies",{groups:e.list(i)}):e.text("settings.notifies_none"));let r=De(n.reminder_schedule);if(t.push(n.reminder_schedule===void 0?e.text("settings.reminders_default"):r.length?e.text("settings.reminders",{gaps:e.list(r)}):e.text("settings.reminders_none")),n.throttle!==void 0){let[s,o]=Array.isArray(n.throttle)?n.throttle:[];t.push(s?e.plural("settings.throttle",s,{minutes:o}):e.text("settings.throttle_none"))}return t}function _n(e,n,t=!1){let i=lr(e,Da,n.kind),r=[e.text(t?"settings.heading_generator":"settings.heading",{name:n.name,kind:i})];if(r.push(e.text(n.acknowledgeable===!1?"settings.priority_not_acknowledgeable":"settings.priority_acknowledgeable",{priority:lr(e,Fa,String(n.priority??"warning"))})),n.latching&&r.push(e.text("settings.latching")),t){n.name_template&&r.push(e.text("settings.alert_names",{template:q(n.name_template)}));let a=Ba(e,n.targets);r.push(a.length?e.text("settings.targets",{targets:gn(e,a)}):e.text("settings.targets_none"))}else n.subject_entity&&r.push(e.text("settings.subject",{entity:String(n.subject_entity)}));r.push(...za(e,n,t).map((a,l)=>l?`  ${a}`:e.text("settings.fires_when",{condition:a})));for(let a of["title","message","display_message","reminder_title","reminder_message","done_title","done_message"])n[a]&&r.push(e.text(`settings.${a}`,{text:q(n[a])}));r.push(...Ka(e,n));let s=Array.isArray(n.buttons)?n.buttons:[];if(s.length){let a=s.map(l=>l.require_unlock?e.text("settings.button_unlocked",{label:String(l.label)}):String(l.label));r.push(e.text("settings.buttons",{labels:e.list(a)}))}if(n.button_snooze_duration){let a=Fe(e,n.button_snooze_duration);r.push(e.text("settings.snooze_button",{duration:a}))}let o=Array.isArray(n.supersedes)?n.supersedes:[];if(o.length){let a=gn(e,o.map(l=>Ha(e,l)));r.push(e.text("settings.supersedes",{alerts:a}))}return n.proxy_switch&&n.proxy_snooze_button?r.push(e.text("settings.proxy_both")):n.proxy_switch?r.push(e.text("settings.proxy_switch")):n.proxy_snooze_button&&r.push(e.text("settings.proxy_snooze")),r.join(`
`)}async function yn(e,n){let t=n??{},i=t.message??String(n),r=t.translation_domain;if(!e?.loadBackendTranslation||!r||!t.translation_key)return i;try{return(await e.loadBackendTranslation("exceptions",r))(`component.${r}.exceptions.${t.translation_key}.message`,t.translation_placeholders)||i}catch{return i}}var dr={summary:"transfer.summary_title",export:"transfer.export_title",import:"transfer.import_title"},ja=/Mac|iPhone|iPad/.test(navigator.platform)?"\u2318C":"Ctrl+C",Ga=e=>e?.message??String(e);async function qa(e,n){try{return await navigator.clipboard.writeText(e),!0}catch{return n?.select(),document.execCommand("copy")}}function Ya(e,n){let t=URL.createObjectURL(new Blob([e],{type:"text/yaml"})),i=document.createElement("a");i.href=t,i.download=n,document.body.append(i),i.click(),i.remove(),setTimeout(()=>URL.revokeObjectURL(t),1e3)}var Me=class extends E{constructor(){super();this._localizer=new M(this);this._copy=async()=>{let t=this.renderRoot.querySelector("textarea");this._note=await qa(this._text(),t)?A(this.hass,"copied"):this._p.text("transfer.press_to_copy",{keys:ja}),window.setTimeout(()=>this._note=void 0,2e3)};this._download=()=>{let t=new Date().toISOString().slice(0,10),i=this.entityId?this.entityId.split(".").pop():t;Ya(this._yaml,`alert-redux-${i}.yaml`)};this._chooseFile=async t=>{let i=t.target.files?.[0];i&&(this._input=await i.text(),this._result=this._error=void 0)};this._close=()=>{this.dispatchEvent(new CustomEvent("closed"))};this.mode="export",this._yaml="",this._view="yaml",this._busy=!1,this._input="",this._overwrite=!1}get _p(){return this._localizer.phrases}connectedCallback(){super.connectedCallback(),this.mode!=="import"&&(this._view=this.mode==="summary"?"summary":"yaml",this._load())}render(){let t=this._p;return h`
      <alert-redux-dialog .heading=${t.text(dr[this.mode])} @closed=${this._close}>
        ${this.mode==="import"?this._renderImport():this._renderExport()}
        <button slot="actions" @click=${this._close}>${A(this.hass,"close")}</button>
        ${this.mode==="import"?h`
              <button slot="actions" ?disabled=${this._busy||!this._input.trim()} @click=${()=>this._import(!0)}>
                ${t.text("transfer.check")}
              </button>
              <button
                slot="actions"
                class="primary"
                ?disabled=${this._busy||!this._input.trim()}
                @click=${()=>this._import(!1)}
              >
                ${t.text("transfer.import")}
              </button>
            `:h`
              <button slot="actions" ?disabled=${!this._text()} @click=${this._copy}>
                ${this._note??A(this.hass,"copy")}
              </button>
              ${this._view==="yaml"?h`<button slot="actions" class="primary" ?disabled=${!this._yaml} @click=${this._download}>
                    ${A(this.hass,"download")}
                  </button>`:f}
            `}
      </alert-redux-dialog>
    `}_renderExport(){let t=this._p;return h`
      ${this.mode==="summary"?h`<div class="views">
            ${["summary","yaml"].map(i=>h`<button
                class="chip-button"
                aria-pressed=${this._view===i?"true":"false"}
                @click=${()=>this._view=i}
              >
                ${t.text(i==="summary"?"transfer.summary":"transfer.definition")}
              </button>`)}
          </div>`:f}
      ${this._error?h`<pre class="error">${this._error}</pre>`:h`<textarea
            readonly
            aria-label=${t.text(dr[this.mode])}
            .value=${this._busy?t.text("forms.loading"):this._text()}
          ></textarea>`}
      ${this._view==="yaml"?h`<div class="hint">${t.text("transfer.export_hint")}</div>`:f}
    `}_renderImport(){let t=this._p;return h`
      <div class="hint">${t.text("transfer.import_hint")}</div>
      <textarea
        aria-label=${t.text("transfer.definitions")}
        placeholder="format: alert_redux&#10;version: 1&#10;alerts: []&#10;generators: []"
        .value=${this._input}
        @input=${i=>{this._input=i.target.value,this._result=this._error=void 0}}
      ></textarea>
      <input type="file" accept=".yaml,.yml,.json,text/yaml,application/json" @change=${this._chooseFile} />
      <label class="check">
        <input
          type="checkbox"
          .checked=${this._overwrite}
          @change=${i=>this._overwrite=i.target.checked}
        />
        ${t.text("transfer.overwrite")}
      </label>
      ${this._error?h`<pre class="error">${this._error}</pre>`:f}
      ${this._result?h`<pre class="result">${this._result}</pre>`:f}
    `}_text(){return this._view==="summary"?this._summary():this._yaml}_summary(){let t=this._p;return[...(this._file?.alerts??[]).map(i=>_n(t,i)),...(this._file?.generators??[]).map(i=>_n(t,i,!0))].join(`

`)}async _load(){if(this.hass){this._busy=!0;try{let i=(await this.hass.callService("alert_redux","export",this.entityId?{entity_id:this.entityId}:{},void 0,!1,!0))?.response??{};this._file=i,this._yaml=ar(i,{lineWidth:-1,noRefs:!0})}catch(t){this._error=await yn(this.hass,t)}finally{this._busy=!1}}}async _import(t){if(!this.hass)return;this._error=this._result=void 0;let i;try{i=Gi(this._input)}catch(r){this._error=this._p.text("transfer.invalid_yaml",{error:Ga(r)});return}this._busy=!0;try{let r=await this.hass.callService("alert_redux","import",{definitions:i,overwrite:this._overwrite,dry_run:t},void 0,!1,!0);this._result=this._resultText(r?.response??{},t)}catch(r){this._error=await yn(this.hass,r)}finally{this._busy=!1}}_resultText(t,i){let r=this._p,s=[r.text(i?"transfer.checked":"transfer.imported")];for(let[o,a]of[["created",i?"transfer.would_create":"transfer.created"],["updated",i?"transfer.would_replace":"transfer.replaced"],["unchanged","transfer.unchanged"]]){let l=t[o]??[];l.length&&s.push(r.text(a,{names:r.list(l.map(d=>d.name))}))}return s.join(`
`)}};Me.properties={hass:{attribute:!1},mode:{type:String},entityId:{type:String},_yaml:{state:!0},_file:{state:!0},_view:{state:!0},_error:{state:!0},_busy:{state:!0},_note:{state:!0},_input:{state:!0},_overwrite:{state:!0},_result:{state:!0}},Me.styles=[z,R`
      textarea {
        box-sizing: border-box;
        width: 100%;
        min-height: 220px;
        resize: vertical;
        padding: 8px;
        border-radius: 8px;
        border: 1px solid var(--divider-color);
        background: var(--secondary-background-color, transparent);
        color: var(--primary-text-color);
        font: 0.8rem/1.4 var(--code-font-family, monospace);
      }
      .views {
        display: flex;
        gap: 6px;
      }
      button.chip-button[aria-pressed="true"] {
        border-color: transparent;
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
      }
      .hint {
        font-size: 0.85rem;
        color: var(--secondary-text-color);
      }
      pre {
        margin: 0;
        padding: 8px 10px;
        border-radius: 8px;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
        font: 0.8rem/1.4 var(--code-font-family, monospace);
      }
      pre.error {
        background: color-mix(in srgb, var(--error-color, #db4437) 14%, transparent);
      }
      pre.result {
        background: color-mix(in srgb, var(--primary-text-color) 7%, transparent);
      }
      label.check {
        display: flex;
        align-items: center;
        gap: 8px;
      }
    `];customElements.get("alert-redux-transfer-dialog")||customElements.define("alert-redux-transfer-dialog",Me);var Wa=3e4,Va=[60,240,480,1440,10080],ze=class extends E{constructor(){super();this._pagingKey="";this._localizer=new M(this);this._busy=new Set,this._untilOpen=!1,this._page=0,this._listMin=0}static getStubConfig(){return{}}static async getConfigForm(){let t=await nt(ee());return{schema:[{name:"title",selector:{text:{}}},{name:"page_size",selector:{number:{min:1,mode:"box"}}}],computeLabel:i=>i.name==="page_size"?t.text("admin_editor.page_size"):void 0,computeHelper:i=>i.name==="page_size"?t.text("admin_editor.page_size_help"):void 0}}get _p(){return this._localizer.phrases}setConfig(t){this._config=t}getCardSize(){return 1+(this.hass?de(this.hass).length:1)}getGridOptions(){return{columns:12,min_columns:6}}connectedCallback(){super.connectedCallback(),this._tick=window.setInterval(()=>this.requestUpdate(),Wa)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._tick)}willUpdate(){let t=`${this._pageSize()}:${this.hass?de(this.hass).length:0}`;t!==this._pagingKey&&(this._pagingKey=t,this._listMin=0)}updated(){if(!this._pageSize())return;let t=this.renderRoot.querySelector(".list-inner")?.offsetHeight??0;t>this._listMin&&(this._listMin=t)}shouldUpdate(t){if(t.size!==1||!t.has("hass"))return!0;let i=t.get("hass");if(!i||!this.hass||i.user?.is_admin!==this.hass.user?.is_admin)return!0;let r=this.hass;if(it(i,r))return!0;let s=r.states,o=i.states,a=l=>X(l)||Ve(r,s[l])||Ve(i,o[l]);for(let l in s)if(s[l]!==o[l]&&a(l))return!0;for(let l in o)if(!(l in s)&&a(l))return!0;return!1}_pageSize(){let t=Math.floor(Number(this._config?.page_size));return t>=1?t:void 0}render(){if(!this.hass||!this._config)return f;let t=de(this.hass),i=N.flatMap(u=>t.filter(p=>p.priority===u).sort(Lt)),r=this._pageSize(),s=r?Math.ceil(i.length/r):1,o=Math.min(this._page,Math.max(s-1,0)),a=r?i.slice(o*r,(o+1)*r):i,l=this._config.title,d=this.hass.user?.is_admin??!1,c=this._p;return h`
      <ha-card .header=${l||void 0}>
        <div class="content ${l?"has-header":""}">
          <div class="toolbar">
            <button @click=${()=>this._transfer={mode:"export"}}>
              <ha-icon icon="mdi:export"></ha-icon>${c.text("admin.export")}
            </button>
            ${d?h`<button @click=${()=>this._transfer={mode:"import"}}>
                    <ha-icon icon="mdi:import"></ha-icon>${c.text("admin.import")}
                  </button>
                  <button @click=${()=>this._add("alert")}>
                    <ha-icon icon="mdi:plus"></ha-icon>${c.text("admin.add_alert")}
                  </button>
                  <button @click=${()=>this._add("generator")}>
                    <ha-icon icon="mdi:plus"></ha-icon>${c.text("admin.add_generator")}
                  </button>`:f}
          </div>
          <div class="list" style=${s>1?`min-height: ${this._listMin}px`:""}>
            <div class="list-inner">${this._renderGroups(t,a)}</div>
          </div>
          ${s>1?this._renderPager(o,s):f}
          ${this._renderGenerators()}
        </div>
      </ha-card>
      ${this._flow?h`<alert-redux-flow-dialog
            .hass=${this.hass}
            .subentryType=${this._flow.type}
            .entryId=${this._flow.entryId}
            .subentryId=${this._flow.subentryId}
            @closed=${()=>this._flow=void 0}
          ></alert-redux-flow-dialog>`:f}
      ${this._delete?this._renderDelete(this._delete):f}
      ${this._transfer?h`<alert-redux-transfer-dialog
            .hass=${this.hass}
            .mode=${this._transfer.mode}
            .entityId=${this._transfer.entityId}
            @closed=${()=>this._transfer=void 0}
          ></alert-redux-transfer-dialog>`:f}
    `}_renderGroups(t,i){return i.length?N.map(r=>{let s=i.filter(a=>a.priority===r);if(!s.length)return f;let o=t.filter(a=>a.priority===r).length;return h`
        <div class="section-title p-${r}">
          <span class="dot"></span>${ce(this.hass,r)} (${o})
        </div>
        <div class="group">${s.map(a=>this._renderRow(a))}</div>
      `}):h`<div class="empty">${this._p.text("admin.none_configured")}</div>`}_renderGenerators(){if(!this.hass)return f;let t=Un(this.hass).filter(i=>!i.alerts.length).sort(Lt);return t.length?h`
      <div class="section-title generators">
        <ha-icon icon="mdi:creation"></ha-icon>${this._p.text("admin.empty_generators")}
        (${t.length})
      </div>
      <div class="group">${t.map(i=>this._renderGenerator(i))}</div>
    `:f}_renderGenerator(t){let i=this.hass?.user?.is_admin??!1,r=this._busy.has(t.entityId),s=this._p;return h`
      <div class="row generator">
        <div class="line">
          <ha-icon icon="mdi:creation" @click=${()=>this._moreInfo(t)}></ha-icon>
          <div class="text">
            <div class="name" @click=${()=>this._moreInfo(t)}>${t.name}</div>
            <div class="meta">${s.text("admin.empty_generator")}</div>
          </div>
          <div class="controls">
            <button
              aria-label=${s.text("admin.summary_of",{name:t.name})}
              title=${s.text("admin.summary")}
              @click=${()=>this._transfer={mode:"summary",entityId:t.entityId}}
            >
              <ha-icon icon="mdi:text-box-outline"></ha-icon>
            </button>
            ${i?h`<button
                    aria-label=${s.text("admin.edit_name",{name:t.name})}
                    title=${A(this.hass,"edit")}
                    ?disabled=${r}
                    @click=${()=>this._editGenerator(t)}
                  >
                    <ha-icon icon="mdi:pencil-outline"></ha-icon>
                  </button>
                  <button
                    aria-label=${s.text("admin.delete_name",{name:t.name})}
                    title=${A(this.hass,"delete")}
                    ?disabled=${r}
                    @click=${()=>this._confirmDeleteGenerator(t)}
                  >
                    <ha-icon icon="mdi:delete-outline"></ha-icon>
                  </button>`:f}
          </div>
        </div>
      </div>
    `}_renderPager(t,i){let r=this._p;return h`
      <div class="pager">
        <button
          class="chip-button"
          aria-label=${r.text("admin.previous_page")}
          ?disabled=${t===0}
          @click=${()=>this._page=t-1}
        >
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        <span>${r.text("admin.page",{page:t+1,pages:i})}</span>
        <button
          class="chip-button"
          aria-label=${r.text("admin.next_page")}
          ?disabled=${t>=i-1}
          @click=${()=>this._page=t+1}
        >
          <ha-icon icon="mdi:chevron-right"></ha-icon>
        </button>
      </div>
    `}_renderRow(t){let i=this.hass?.user?.is_admin??!1,r=this._busy.has(t.entityId),s=t.state==="disabled",o=this._p;return h`
      <div class="row p-${t.priority} ${t.state}">
        <div class="line">
          <ha-icon .icon=${t.icon} @click=${()=>this._moreInfo(t)}></ha-icon>
          <div class="text">
            <div class="name" @click=${()=>this._moreInfo(t)}>${t.name}</div>
            <div class="meta">
              ${this._kindMeta(t)} ·
              <span class="state ${t.state}">${this._state(t)}</span>
              ${this._detail(t)}${this._superseded(t)}
            </div>
          </div>
          <div class="controls">
            <button
              aria-label=${o.text("admin.summary_of",{name:t.name})}
              title=${o.text("admin.summary")}
              @click=${()=>this._transfer={mode:"summary",entityId:t.entityId}}
            >
              <ha-icon icon="mdi:text-box-outline"></ha-icon>
            </button>
            ${i?h`<button
                    aria-label=${o.text("admin.edit_name",{name:t.name})}
                    title=${A(this.hass,"edit")}
                    ?disabled=${r}
                    @click=${()=>this._edit(t)}
                  >
                    <ha-icon icon="mdi:pencil-outline"></ha-icon>
                  </button>
                  ${s?h`<button
                        class="primary"
                        ?disabled=${r}
                        @click=${()=>this._call(t,"enable")}
                      >
                        <ha-icon icon="mdi:bell-outline"></ha-icon>${A(this.hass,"enable")}
                      </button>`:h`<button ?disabled=${r} @click=${()=>this._call(t,"disable")}>
                        <ha-icon icon="mdi:bell-off-outline"></ha-icon>${A(this.hass,"disable")}
                      </button>`}
                  <button
                    ?disabled=${r}
                    aria-expanded=${this._menu===t.entityId?"true":"false"}
                    @click=${()=>this._toggleMenu(t)}
                  >
                    <ha-icon icon="mdi:timer-pause-outline"></ha-icon>${o.text("admin.suspend")}<ha-icon
                      class="caret"
                      icon=${this._menu===t.entityId?"mdi:menu-up":"mdi:menu-down"}
                    ></ha-icon>
                  </button>
                  <button
                    aria-label=${o.text("admin.delete_name",{name:t.name})}
                    title=${A(this.hass,"delete")}
                    ?disabled=${r}
                    @click=${()=>this._confirmDelete(t)}
                  >
                    <ha-icon icon="mdi:delete-outline"></ha-icon>
                  </button>`:f}
          </div>
        </div>
        ${i&&this._menu===t.entityId?this._renderMenu(t,r):f}
      </div>
    `}_renderMenu(t,i){let r=this._p;return h`
      <div class="choices" role="group" aria-label=${r.text("admin.suspend_for")}>
        <span class="label">${r.text("admin.suspend_for")}</span>
        ${Va.map(s=>h`<button
            class="chip-button"
            ?disabled=${i}
            @click=${()=>this._suspend(t,{duration:{minutes:s}})}
          >
            ${s===10080?r.unit(1,"week","long"):pe(r,s*6e4)}
          </button>`)}
        <button
          class="chip-button"
          ?disabled=${i}
          aria-expanded=${this._untilOpen?"true":"false"}
          @click=${()=>this._untilOpen=!this._untilOpen}
        >
          ${r.text("admin.until_choice")}
        </button>
        ${this._untilOpen?h`<div class="until">
              <input
                type="datetime-local"
                aria-label=${r.text("admin.suspend_until")}
                .value=${Xn(this.hass)}
              />
              <button class="primary chip-button" ?disabled=${i} @click=${()=>this._suspendUntil(t)}>${r.text("admin.suspend")}</button>
            </div>`:f}
      </div>
    `}_renderDelete(t){let{name:i,generator:r,referrers:s}=t,o=this._p;return h`
      <alert-redux-dialog
        .heading=${o.text(r?"admin.delete_generator_title":"admin.delete_alert_title")}
        @closed=${()=>this._delete=void 0}
      >
        <div>
          ${o.rich(r?"admin.delete_generator":"admin.delete_alert",{name:h`<b>${i}</b>`})}
        </div>
        ${s.length?h`<div>
              ${o.text("admin.delete_referrers",{names:o.list(s)})}
            </div>`:f}
        <button slot="actions" @click=${()=>this._delete=void 0}>
          ${A(this.hass,"cancel")}
        </button>
        <button slot="actions" class="primary" @click=${()=>this._deleteNow(t)}>
          ${A(this.hass,"delete")}
        </button>
      </alert-redux-dialog>
    `}_generatorName(t){let i=t.generatedBy?this.hass?.states[t.generatedBy]:void 0;return Tt(i,t.generatedBy??t.name)}async _add(t){if(this.hass)try{let i=await ci(this.hass);i&&(this._flow={type:t,entryId:i})}catch(i){this._notify(i)}}async _edit(t){let i=await this._target(t);i&&(this._flow=i)}async _confirmDelete(t){let i=await this._target(t);if(!i?.subentryId)return;let r=Object.values(this.hass?.states??{}).filter(o=>X(o.entity_id)&&Array.isArray(o.attributes.supersedes)&&o.attributes.supersedes.includes(t.entityId)).map(o=>String(o.attributes.friendly_name??o.entity_id)),s=i.type==="generator";this._delete={name:s?this._generatorName(t):t.name,entryId:i.entryId,subentryId:i.subentryId,generator:s,referrers:r}}async _editGenerator(t){let i=await this._subentry(t.entityId);i&&(this._flow={type:"generator",...i})}async _confirmDeleteGenerator(t){let i=await this._subentry(t.entityId);i&&(this._delete={name:t.name,...i,generator:!0,referrers:[]})}async _subentry(t){if(this.hass)try{return await Bt(this.hass,t)}catch(i){this._notify(i);return}}async _deleteNow(t){if(this._delete=void 0,!!this.hass)try{await di(this.hass,t.entryId,t.subentryId)}catch(i){this._notify(i)}}async _target(t){if(this.hass)try{let i=await Bt(this.hass,t.generatedBy??t.entityId);return i&&{type:t.generatedBy?"generator":"alert",...i}}catch(i){this._notify(i);return}}_notify(t){this._fire("hass-notification",{message:t?.message??String(t)})}_kind(t){let i=this.hass?.states[t.entityId],r=i?this.hass?.formatEntityAttributeValue?.(i,"kind"):void 0;return r&&r!==t.kind?r:Hn[t.kind]??t.kind}_kindMeta(t){let i=this._kind(t);if(!t.generatedBy)return i;let r=this._p,s=this.hass?.states[t.generatedBy],o=String(s?.attributes.friendly_name??t.generatedBy);return r.rich("admin.generated_kind",{kind:i,generated:h`<span class="generated" title=${r.text("admin.generated_by",{name:o})}
        >${r.text("admin.generated")}</span
      >`})}_state(t){let i=this.hass?.states[t.entityId],r=i?this.hass?.formatEntityState?.(i):void 0;return r&&r!==t.state?r:Nt[t.state]??t.state}_detail(t){let i=this._p,r=s=>({time:Xe(this.hass,s)});return t.state==="disabled"?t.disabledUntil?i.text("admin.until",r(t.disabledUntil)):f:(t.state==="ack"||t.state==="latched")&&t.snoozedUntil?i.text("admin.snoozed_until",r(t.snoozedUntil)):t.state==="latched"&&t.lastEnded?i.text("admin.stopped",r(t.lastEnded)):We(t)&&t.firingSince?i.text("admin.since",r(t.firingSince)):t.state==="no_data"&&t.noDataSince?i.text("admin.no_data_for",{duration:he(i,t.noDataSince)}):f}_superseded(t){if(!We(t)||!t.supersededBy.length)return f;let i=this._p,r=t.supersededBy.map(a=>String(this.hass?.states[a]?.attributes.friendly_name??a)),[s]=r,o=r.length>1?i.text("admin.superseded_by_more",{name:s,more:r.length-1}):i.text("admin.superseded_by",{name:s});return h` · <span
        class="superseded"
        title=${i.text("admin.superseded_by_all",{names:i.list(r)})}
        >${o}</span
      >`}_toggleMenu(t){this._untilOpen=!1,this._menu=this._menu===t.entityId?void 0:t.entityId}_suspendUntil(t){let i=this.renderRoot.querySelector('input[type="datetime-local"]');if(!i?.value)return;let r=Zn(this.hass,i.value);Number.isNaN(r.getTime())||this._suspend(t,{until:r.toISOString()})}_suspend(t,i){this._menu=void 0,this._untilOpen=!1,this._call(t,"suspend",i)}async _call(t,i,r={}){if(this.hass){this._busy=new Set(this._busy).add(t.entityId);try{await this.hass.callService("alert_redux",i,{entity_id:t.entityId,...r})}catch{}finally{let s=new Set(this._busy);s.delete(t.entityId),this._busy=s}}}_moreInfo(t){this._fire("hass-more-info",{entityId:t.entityId})}_fire(t,i){this.dispatchEvent(new CustomEvent(t,{detail:i,bubbles:!0,composed:!0}))}};ze.properties={hass:{attribute:!1},_config:{state:!0},_busy:{state:!0},_menu:{state:!0},_untilOpen:{state:!0},_page:{state:!0},_listMin:{state:!0},_transfer:{state:!0},_flow:{state:!0},_delete:{state:!0}},ze.styles=[z,R`
      .content {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 16px;
      }
      .content.has-header {
        padding-top: 0;
      }
      .section-title.generators {
        margin-top: 8px;
      }
      .row.generator > .line > ha-icon {
        color: var(--secondary-text-color);
      }
      .section-title .dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: var(--c);
      }
      .group {
        display: flex;
        flex-direction: column;
        border: 1px solid var(--divider-color);
        border-radius: 12px;
        margin-bottom: 4px;
      }
      .row {
        padding: 8px 12px;
      }
      .row + .row {
        border-top: 1px solid var(--divider-color);
      }
      .line {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px 10px;
      }
      .line > ha-icon {
        color: var(--c);
        flex-shrink: 0;
        cursor: pointer;
        --mdc-icon-size: 22px;
      }
      .text {
        flex: 1;
        min-width: 150px;
      }
      .name {
        font-weight: 500;
        color: var(--primary-text-color);
        cursor: pointer;
        overflow-wrap: anywhere;
      }
      .meta {
        font-size: 0.8rem;
        color: var(--secondary-text-color);
      }
      .generated,
      .superseded {
        font-style: italic;
      }
      .state {
        display: inline-block;
        padding: 0 7px;
        border-radius: 8px;
        line-height: 1.3rem;
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--primary-text-color);
        background: color-mix(in srgb, var(--primary-text-color) 8%, transparent);
      }
      .state.active {
        background: color-mix(in srgb, var(--c) 30%, transparent);
      }
      .state.ack {
        background: color-mix(in srgb, var(--c) 14%, transparent);
      }
      .state.latched {
        background: color-mix(in srgb, var(--c) 22%, transparent);
        outline: 1px dashed var(--c);
        outline-offset: -1px;
      }
      .state.no_data {
        background: color-mix(in srgb, var(--warning-color, #ffa600) 20%, transparent);
      }
      .row.disabled > .line > ha-icon,
      .row.disabled .name {
        opacity: 0.55;
      }
      .controls {
        display: flex;
        flex-wrap: wrap;
        justify-content: flex-end;
        gap: 6px;
        margin-left: auto;
      }
      .controls button {
        padding: 4px 12px;
        font-size: 0.8rem;
        --mdc-icon-size: 16px;
      }
      .choices {
        margin-top: 8px;
      }
      .until {
        display: flex;
        flex-wrap: wrap;
        justify-content: flex-end;
        align-items: center;
        gap: 6px;
        flex-basis: 100%;
      }
      input[type="datetime-local"] {
        font: inherit;
        font-size: 0.85rem;
        padding: 3px 8px;
        border-radius: 8px;
        border: 1px solid var(--divider-color);
        background: var(--card-background-color, transparent);
        color: var(--primary-text-color);
        color-scheme: light dark;
      }
      .empty {
        color: var(--secondary-text-color);
        font-size: 0.9rem;
      }
      .toolbar {
        display: flex;
        flex-wrap: wrap;
        justify-content: flex-end;
        gap: 8px;
      }
      .toolbar button {
        white-space: nowrap;
        padding: 4px 12px;
        font-size: 0.8rem;
        --mdc-icon-size: 16px;
      }
      .list-inner {
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .pager {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
        color: var(--secondary-text-color);
        font-size: 0.85rem;
      }
    `];customElements.get("alert-redux-admin-card")||(customElements.define("alert-redux-admin-card",ze),window.customCards=window.customCards??[],window.customCards.push({type:"alert-redux-admin-card",get name(){return Z(ee()).text("admin.name")},get description(){return Z(ee()).text("admin.description")}}));
