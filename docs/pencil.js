// Read the same plate IDs as the installed skill. The original set has no 8B.
;(()=>{
  const styles=[
    [['Chì Nhật Bản','Pencil & wash'],['Giấy ngà, nét chì mảnh và màu nước nhạt làm chiếc áo vàng nổi bật.','Fine graphite and pale washes leave room for the yellow jacket on ivory paper.']],
    [['Ký họa phố','Urban sketch'],['Nét bút kim giữ hình khối. Màu nước loang ra ngoài đường viền.','Fine ink defines the buildings while loose colour slips past their edges.']],
    [['Chì than','Charcoal'],['Những mảng đen dày ôm lấy vùng sáng, chỉ chừa một chấm màu.','Dense charcoal shapes frame the light, with a single hint of colour.']],
    [['Chì màu','Coloured pencil'],['Chì màu và phấn tiên phủ nhiều lớp, giữ hơi ấm trong cả vùng bóng.','Layers of coloured pencil and pastel keep even the shadows warm.']],
    [['Bút bi','Ballpoint'],['Mực xanh đan chéo trên trang vở. Vài nét đỏ dẫn mắt tới chi tiết nhỏ.','Blue crosshatching sits on ruled paper. A few red marks draw the eye.']],
    [['Phấn trắng','White chalk'],['Mặt giấy sẫm thành bóng tối. Phấn trắng bắt sáng ở tóc, vai và những mép xa.','Dark paper holds the shadows. White chalk catches the hair, shoulders and distant edges.']],
    [['Chì đỏ nâu','Sanguine'],['Chì nâu đỏ tạo khối trên giấy màu đất, phấn trắng nhấn những chỗ đón sáng.','Red chalk builds form on warm paper. White highlights lift the sunlit edges.']],
    [['Chì kim','Mechanical pencil'],['Nét chì mảnh để lộ đường dựng phối cảnh. Kiểu 8 chỉ có mẫu phố đường tàu.','Fine pencil leaves the perspective guides visible. Style 8 has only a railway street study.']]
  ]
  const value=new URL(location).searchParams.get('pencil')||''
  let id=/^[1-8][AB]$/.test(value)?Number(value[0]):1
  let scene=/^[1-7]B$/.test(value)?'B':'A'
  const list=$('#swatches'),plate=$('#plate'),copy=$('#copy-style'),feedback=$('#style-feedback')
  const scenes=$$('[data-scene]')
  const buttons=styles.map(([title],i)=>{
    const b=document.createElement('button')
    b.innerHTML='<img alt="" loading="lazy" width="360" height="203" src="pencil/'+(i+1)+'.jpg"><span class="medium-name"><small>'+pad(i+1)+'</small> '+both(title)+'</span>'
    b.onclick=()=>{id=i+1;if(id===8)scene='A';render(true)}
    list.append(b)
    return b
  })
  function render(update=false){
    const code=id+scene
    const [title,note]=styles[id-1]
    const where=local(scene==='A'?['Phố đường tàu','Railway street']:['Bờ sông cỏ lau','Riverside reeds'])
    const imagePath='pencil/'+code+'.webp'
    if(plate.getAttribute('src')!==imagePath)plate.src=imagePath
    plate.alt=where+' · '+local(title)
    $('#plate-name').textContent=code+' · '+local(title)
    $('#plate-note').textContent=local(note)
    buttons.forEach((b,i)=>{
      b.setAttribute('aria-pressed',String(i+1===id))
      const thumb=b.querySelector('img')
      const file='pencil/'+(i+1)+(scene==='B'&&i<7?'B':'')+'.jpg'
      if(thumb.getAttribute('src')!==file)thumb.src=file
    })
    for(const b of scenes){
      b.disabled=id===8&&b.dataset.scene==='B'
      b.setAttribute('aria-pressed',String(b.dataset.scene===scene))
    }
    feedback.textContent=''
    copy.textContent=local(['Sao chép lệnh ','Copy prompt '])+code
    if(update){
      const url=new URL(location)
      url.searchParams.set('pencil',code)
      url.hash='pencil'
      history.replaceState(null,'',url)
    }
  }
  scenes.forEach(b=>b.onclick=()=>{scene=b.dataset.scene;render(true)})
  document.addEventListener('locale',()=>render())
  copy.onclick=async()=>{
    const mode=$('[data-mode][aria-pressed=true]')?.textContent.trim()||'Auto'
    const start='$video-art '+mode+' · Pencil '+id+scene+' · Hybrid · '+local(styles[id-1][0])+'. '
    const brief=local(scene==='A'
      ?['Dựng 15 giây cô gái áo vàng dừng trước chắn tàu. Gió lay tóc, đèn đỏ chớp rồi thanh chắn từ từ hạ xuống.','Draw a 15-second scene. A woman in a yellow jacket stops at a railway crossing. The breeze catches her hair, a red light blinks and the barrier lowers.']
      :['Dựng 15 giây cô gái áo vàng chạy dọc bờ sông. Máy quay song song với bước chân. Cỏ lau và tóc bay cùng chiều gió.','Draw a 15-second tracking shot of a woman in a yellow jacket running along a riverbank. Follow her stride and let the reeds and her hair catch the same breeze.'])
    try{
      await navigator.clipboard.writeText(start+brief)
      feedback.textContent=local(['Đã sao chép. Dán vào cuộc trò chuyện để thử.','Copied. Paste into your chat to try it.'])
    }catch{
      feedback.textContent=start+brief
      getSelection().selectAllChildren(feedback)
    }
  }
  render()
})()
