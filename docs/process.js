const steps = [
  [['Ảnh và ý tưởng','Pictures and intent'],
   ['Bạn chọn cảm xúc, độ dài và nơi sẽ chiếu phim. Nếu chưa có ảnh, trợ lý phác từng cảnh. Chọn toàn cảnh trải ngang, góc thật xa theo phong cách Đêm tuyết hoặc cận cảnh để thấy rõ hành động.',
   'Choose a mood, duration and screen format. If you have no pictures yet, the assistant plans one for each shot. Choose a wide landscape, a distant Snow Night composition that emphasises scale, or a close-up of an action.']],
  [['Kịch bản và chuyển động','Storyboard and motion'],
   ['Trợ lý vẽ đường đi trên ảnh để bạn chỉnh trước khi dựng phim. Thử kéo mũi tên trên cầu đá rồi bấm Chạy thử.',
    'The agent maps movement on a still so you can adjust it before rendering. Drag the arrow on the bridge, then press Preview.']],
  [['Chọn kỹ thuật cho từng cảnh','Choose the tools for each shot'],
   ['Với từng góc máy, trợ lý chọn phần giữ từ ảnh, phần cần dựng khối, cách tạo chuyển động cho từng người và hiệu ứng thời tiết. Kế hoạch lưu cả lý do bỏ qua một kỹ thuật để có thể tiếp tục khi phiên làm việc bị ngắt. Một lượt kiểm tra độc lập đối chiếu kế hoạch với ảnh và các giới hạn bạn đặt ra.',
    'For each shot the assistant records which parts need geometry, how each person moves, which effects belong and why others are skipped. Work can resume from this plan. An independent review compares the plan with your images and constraints.']],
  [['Dựng thử chuyển động','Test the movement'],
   ['Thử đoạn khó ở kích thước xuất. Xem ở tốc độ thật để phát hiện bàn chân trượt, vạt áo bị cắt hay ngọn núi bị kéo theo mây. Sau đó dựng bản chuyển động của cả phim.',
    'Test the hardest passage at delivery size and normal speed. Check for sliding feet, clipped sleeves or mountains that shift with the clouds, then build a motion pass for the whole film.']],
  [['Hoàn thiện hình và tiếng','Finish the picture and sound'],
   ['Khi chuyển động đã ổn, trợ lý tinh chỉnh vật liệu, màu, ánh sáng và chuyển cảnh. Tiếng nền, tiếng động theo hành động và nhạc được phép sử dụng được ghép theo nhịp phim.',
    'Once the motion works, the assistant refines surfaces, colour, light and transitions. Ambient sound, individual cues and music cleared for the film follow the edit.']],
  [['Kiểm tra và bàn giao','Check and deliver'],
   ['Một lượt xem độc lập rà phim đã nén, đồng bộ tiếng và hình, nhịp cắt và tính liên tục. Sau khi sửa, bạn nhận MP4, mã dựng và kịch bản Prompt.md để chỉnh tiếp hoặc làm phiên bản mới.',
    'A fresh review checks the encoded film for sound sync, cuts and continuity. After corrections you receive the MP4, rendering code and Prompt.md, so you can revisit the edit.']]
]
const stops = {2:['Bạn duyệt tranh và phương án','Review the artwork and plan'],3:['Bạn duyệt chuyển động','Review the motion']}
$('.steps').innerHTML=steps.map(([title,body],i)=>`<li>
  <details name="steps" ${i===1?'id="storyboards" open':''}>
    <summary><small>${pad(i+1)}</small><span>${both(title)}</span></summary>
    <p>${both(body)}</p>
    ${i===1?`<div class="board sample" data-board="fansipan"></div>
      <div class="story-links">
        <div>${both(['Kịch bản HTML tương tác','Interactive HTML storyboards'])}</div>
        <a data-local href="films/fansipan.html#storyboard">Fansipan · ${both(['7 cảnh','7 scenes'])} ${icon('open')}</a>
        <a data-local href="films/ta-xua.html#storyboard">Tà Xùa · ${both(['11 góc máy','11 shots'])} ${icon('open')}</a>
      </div>`:''}
  </details>
  ${stops[i]?`<div class="checkpoint" hidden>${both(stops[i])}</div>`:''}
</li>`).join('')
function chooseMode(mode){
  $$('[data-mode]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode)))
  $$('.checkpoint').forEach(check=>check.hidden=mode==='auto')
  $('.mode-note').innerHTML=both(mode==='auto'?
    ['Trợ lý tự kiểm tra và sửa qua từng bước. Bạn xem bản cuối.','The assistant checks and revises each stage. You review the finished film.']:
    ['Bạn duyệt tranh và cách dựng ở bước 3, rồi duyệt chuyển động ở bước 4 trước khi hoàn thiện.','Approve the artwork and plan after step 3, then the motion after step 4, before finishing.'])
}
$$('[data-mode]').forEach(btn=>btn.onclick=()=>chooseMode(btn.dataset.mode))
chooseMode('auto')

const toolsList = [
  ['space',['Chiều sâu và góc máy','Depth and camera'], '2.5D · 3D · WebGL', 'bridge',null,
   ['Phông xa chia thành nhiều lớp. Khi máy di chuyển, cành lá ở gần lướt qua nhanh hơn núi xa. Với cảnh cần bóng đổ hoặc vật che khuất nhau, trợ lý có thể dựng thêm hình khối 3D và dùng WebGL để thay đổi góc nhìn.',
    'Distant scenery is separated into layers. As the camera moves, nearby branches pass faster than the hills. Where shadows or occlusion matter, 3D geometry and WebGL make it possible to change the viewpoint.']],
  ['motion',['Dáng người và bước chân','Body motion and footwork'],'MoCap · MediaPipe · GNM Body', 'hue','media/hue-mocap.jpg',
   ['MediaPipe đo tư thế qua từng khung hình, một cách ghi chuyển động gọi là MoCap. GNM có thể khớp các điểm đo vào bộ xương 3D. Khi nhân vật nâng đèn, tay có thể đổi hướng mà chân vẫn giữ nhịp đi.',
    'MediaPipe measures poses frame by frame, a form of motion capture (MoCap). GNM can fit these points to a 3D skeleton. A character can raise a lantern without disturbing the rhythm of a step.']],
  ['composite',['Nhân vật trong cảnh','People in the scene'],'Apple Vision · OpenCV', 'fansipan','stills/making.jpg',
   ['Cách dựng lai mặc định ưu tiên hình người từ clip có sẵn khi người đó hiện rõ và có chuyển động. Apple Vision và OpenCV giúp tách vùng người từ đoạn phim được phép dùng, giữ viền tóc và vải ổn định. Lan can đặt phía trước sẽ che gấu áo đúng lúc người đi qua.',
    'For a clearly visible person in motion, the default hybrid approach favours an existing performance. Apple Vision and OpenCV help isolate the subject from authorised footage and steady the edges of hair and fabric. A foreground railing hides the hem at the right moment.']],
  ['surface',['Đá, gỗ và ánh sáng','Stone, wood and light'],'MatSynth · Synth-6K B5', 'ta-xua','stills/ta-xua.jpg',
   ['MatSynth cung cấp thông tin về độ nổi và độ nhám để bề mặt bắt sáng. Thuật toán B5 của Synth-6K phối các vùng vân khác nhau để người xem khó nhận ra họa tiết lặp trên đá, sườn đồi hay mây.',
    'MatSynth supplies surface relief and roughness information that shapes the light. The Synth-6K B5 algorithm blends different texture regions to disguise repeating patterns across rock, hillsides and clouds.']],
  ['wind',['Gió, mây và hơi nóng','Wind, clouds and steam'],'WindField · Reeds · Steam', 'ta-xua','stills/steam.jpg',
   ['Cỏ, mây và hơi nóng cùng chịu một hướng gió nhưng phản ứng ở các nhịp khác nhau. Gốc lau đứng yên, ngọn có độ trễ riêng. Hơi nước đi theo vành từng ly. Tốc độ thác mây được chỉnh riêng với lớp mây xa.',
    'Grass, clouds and steam share a wind direction but respond at different speeds. Each plume bends above a fixed root. Steam follows the rim of its own cup. Clouds spilling over a ridge move independently of distant banks.']],
  ['water',['Nước, chim và vải','Water, birds and cloth'],'Three.js · WebGL · OpenGL · GLSL', 'trang-an','media/trang-egrets.webp',
   ['Trong Tràng An, Three.js dựng mái chèo trong không gian 3D. WebGL tạo sóng ngay nơi mái chèo chạm nước. Cánh chim gập theo từng khớp. Tà áo chia thành ô nhỏ để đón gió. Với cảnh nhiều chi tiết, OpenGL và GLSL giúp xử lý ánh sáng và chuyển động trên GPU.',
    'In Tràng An, Three.js positions each oar in 3D. WebGL starts ripples where the blade touches the water. Wings fold joint by joint. Cloth is divided into small cells that respond to gusts. For detailed scenes, OpenGL and GLSL can process light and motion on the GPU.']],
  ['rendering',['Kết xuất và kiểm tra','Rendering and checks'],'Python · NumPy · FFmpeg · CPU / GPU', 'rice','drawings/rice-lines.webp',
   ['Python điều phối dựng hình và NumPy xử lý các điểm ảnh. FFmpeg ghép khung hình, trộn âm và xuất MP4. Trên Apple M2, thử 180 khung ruộng lúa ở 1920 × 1280 cho kết quả 73,62 ms mỗi khung với CPU và 55,37 ms khi có GPU, trước khi nén.',
    'Python schedules the frames, NumPy handles pixels and FFmpeg assembles the picture and sound into an MP4. In a 180-frame test of the rice terraces at 1920 × 1280 on an Apple M2, each frame took 73.62 ms on CPU and 55.37 ms with GPU assistance, before encoding.']]
]
const deck=$('#deck'),pull=$('#pull')
deck.innerHTML=Array.from({length:5},(_,i)=>`<img loading="lazy" src="drawings/layer-${i}.webp" width="1280" height="720" alt="" style="--i:${i}">`).join('')
const openLayers=()=>deck.style.setProperty('--open',pull.value/100)
let touched=false
pull.oninput=()=>{touched=true;openLayers()}
new IntersectionObserver(([entry],observer)=>{
  if(!entry.isIntersecting)return
  observer.disconnect()
  if(calm.matches){pull.value=72;openLayers();return}
  let start
  requestAnimationFrame(function spread(t){
    if(touched)return
    start??=t
    const u=Math.min(1,(t-start)/1950)
    pull.value=76*u*u*(3-2*u);openLayers()
    if(u<1)requestAnimationFrame(spread)
  })
},{threshold:.32}).observe(deck)
const list=$('#tool-list')
list.innerHTML=toolsList.map(([id,title,names,,,body],i)=>`
 <details id="${id}" name="craft" ${i===0?'open':''}>
   <summary><span>${both(title)}<small>${names}</small></span></summary>
   <p>${both(body)}</p>
   ${id==='rendering'?`<a href="${repo}/tree/main/benchmark/gpu">${both(['Xem số đo gốc','View benchmark data'])} ↗</a>`:''}
 </details>`).join('')
function demo(i){
  const [,,,id,still]=toolsList[i], film=findFilm(id)
  const link=$('#related')
  $('#layers').hidden=!!still
  $('#example').hidden=!still
  if(still)$('#example img').src=still
  link.href=linkFilm(id)
  link.innerHTML=both(['Khám phá phim '+film.title[0],'Explore '+film.title[1]])+' '+icon('open')
}
$$('details',list).forEach((item,i)=>item.addEventListener('toggle',()=>{if(item.open)demo(i)}))
demo(0)

const modules=[
 ['windfield','Gió qua từng lớp','Shared wind','wind'],
 ['branches','Cành cây đung đưa','Swaying branches','branches'],
 ['leaves','Lá rời cành','Falling leaves','leaves'],
 ['water','Vòng sóng','Ripples','water'],
 ['boat','Người và thuyền','Boat and rower','boat'],
 ['grain','Lúa, cỏ và lau','Rice, grass and reeds','rice'],
 ['smoke','Khói bếp','Smoke','smoke'],
 ['gait','Nhịp bước chân','Footsteps','walk'],
 ['flock','Đàn chim','Flocking birds','birds'],
 ['camera','Dịch chuyển máy','Camera travel','camera'],
 ['light','Tia nắng và độ sáng','Sunbeams and exposure','light'],
 ['portal','Qua cửa hang','Through an opening','portal'],
 ['river','Đường sông','River bends'],['rowboat','Nhịp chèo','Rowing'],
 ['blade','Góc mái chèo','Blade angle'],['wake','Sóng đuôi thuyền','Wake'],
 ['surface','Bóng nước','Reflections'],['flight','Nhịp cánh','Wingbeats'],
 ['egret','Cò đáp xuống','Landing'],['glide','Chiều sâu khi máy lướt','Camera parallax']
]
const sourceList=document.createElement('details')
sourceList.className='sources'
sourceList.innerHTML=`<summary>${both(['20 công cụ mô phỏng chuyển động','20 motion tools'])}</summary>
 <div class="module-grid">${modules.map(([name,vi,en,drawing],i)=>{
   const file=i<12?name+'.py':'webgl/'+name+'.mjs'
   return `<a href="${repo}/blob/main/skills/video-art/scripts/videoart/${file}">
    ${drawing?`<img alt="" loading="lazy" src="drawings/t-${drawing}.webp">`:''}
    <span>${both([vi,en])}<code>${name}${drawing?'.py':'.mjs'}</code></span> ${icon('open')}</a>`
 }).join('')}</div>`
$('#techniques').append(sourceList)
