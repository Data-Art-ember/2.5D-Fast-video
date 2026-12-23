const {sin,cos}=Math
export function blade(ph,side,id){
 let f=ph+.075*side*sin(id+ph*.39)+.132*sin(ph)
 let wet=smooth(sin(f))
 return {turn:-side*(.665+.07*sin(id+ph*.45))*cos(f),pitch:-.128-.273*wet-.025*sin(f),wet}
}

function smooth(x){const u=Math.max(0,Math.min(1,(x+.21)/.86));return u*u*(3-2*u)}
