(function(){
 const inputs=[...document.querySelectorAll('[data-pp-cost]')];const total=document.getElementById('pp-budget-total');
 if(!inputs.length||!total)return;
 function render(){let sum=0;for(const x of inputs){const n=Number(x.value);if(Number.isFinite(n)&&n>=0)sum+=Math.round(n*100)}total.textContent=new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR'}).format(sum/100)}
 inputs.forEach(x=>x.addEventListener('input',render));render();
})();
