(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var WA="916291086190";
function wa(m){return "https://wa.me/"+WA+"?text="+encodeURIComponent(m)}
/* header */
var hd=$("#hd");function sc(){hd.classList.toggle("sc",scrollY>10)}addEventListener("scroll",sc,{passive:true});sc();
var bg=$("#bg"),menu=$("#menu");bg&&bg.addEventListener("click",function(){var o=menu.classList.toggle("open");bg.setAttribute("aria-expanded",o)});
var th=$("#th");th&&th.addEventListener("click",function(){var d=document.documentElement,dk=d.dataset.theme?d.dataset.theme=="dark":matchMedia("(prefers-color-scheme:dark)").matches,n=dk?"light":"dark";d.dataset.theme=n;try{localStorage.setItem("theme",n)}catch(e){}});
/* reveal on scroll (content is visible without JS) */
if("IntersectionObserver" in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{threshold:.12});$$(".rv").forEach(function(e,i){e.style.transitionDelay=(i%4)*.08+"s";io.observe(e)})}else{$$(".rv").forEach(function(e){e.classList.add("in")})}
/* pack size chips update the WhatsApp message */
$$(".chips").forEach(function(c){c.addEventListener("click",function(e){var b=e.target.closest(".chip");if(!b)return;$$(".chip",c).forEach(function(x){x.classList.remove("on")});b.classList.add("on");var scope=c.closest(".card")||c.parentNode,a=$("[data-wa]",scope);if(!a)return;var k=c.dataset.kind=="m"?"current pricing and availability":"available pack sizes and pricing";a.href=wa("Hello "+c.dataset.brand+", I am interested in "+c.dataset.name+" ("+b.dataset.pack+"). Please share the "+k+".")})});
/* contact form -> WhatsApp */
var f=$("#cf");if(f)f.addEventListener("submit",function(e){e.preventDefault();var v=function(n){return f.elements[n].value.trim()},errs={},ph=v("p").replace(/[\s-]/g,"");if(f.elements.website.value)return;
if(v("n").length<2)errs.n="Please enter your full name.";if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v("e")))errs.e="Enter a valid email address.";if(!/^(\+91|91|0)?[6-9]\d{9}$/.test(ph))errs.p="Enter a valid Indian mobile number.";if(!v("c"))errs.c="Select a category.";if(v("s").length<3)errs.s="Please add a subject.";if(v("m").length<10)errs.m="Message must be at least 10 characters.";
$$("label",f).forEach(function(l){var i=$("input,select,textarea",l),s=$(".err",l);if(i&&s&&i.name){i.setAttribute("aria-invalid",!!errs[i.name]);s.textContent=errs[i.name]||""}});
$("#ke").textContent=f.elements.k.checked?"":"Please give consent to continue.";
if(Object.keys(errs).length||!f.elements.k.checked){$("#st").textContent="Please fix the highlighted fields.";return}
var b=$("#sb");b.disabled=true;b.textContent="Opening WhatsApp…";
window.open(wa("Hello Arqomira,\nName: "+v("n")+"\nEmail: "+v("e")+"\nMobile: "+v("p")+"\nCategory: "+v("c")+"\nSubject: "+v("s")+"\n\n"+v("m")),"_blank","noopener");
setTimeout(function(){b.disabled=false;b.textContent="Send via WhatsApp";$("#st").textContent="WhatsApp should have opened with your enquiry. Press send there to deliver it."},600)});
/* optional 3D hero: desktop only, after load, never blocks content */
var h=$("#hero3d");
if(h&&innerWidth>=900&&!matchMedia("(prefers-reduced-motion:reduce)").matches&&!(navigator.connection&&navigator.connection.saveData)){
 var go=function(){var a=document.createElement("script");a.src="/assets/vendor/three.min.js";a.onload=function(){var b=document.createElement("script");b.src="/assets/hero3d.js";b.onload=function(){try{window.initHero3D(h)}catch(e){}};document.head.appendChild(b)};document.head.appendChild(a)};
 var run=function(){("requestIdleCallback" in window)?requestIdleCallback(go,{timeout:2500}):setTimeout(go,800)};
 document.readyState=="complete"?run():addEventListener("load",run)}
})();
