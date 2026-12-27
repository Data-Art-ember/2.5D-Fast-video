const steps = [
  [['Ảnh và ý tưởng','Pictures and intent'],
   ['Bạn chọn cảm xúc, độ dài và nơi sẽ chiếu phim. Nếu chưa có ảnh, trợ lý phác từng cảnh. Chọn toàn cảnh trải ngang, góc thật xa theo phong cách Đêm tuyết hoặc cận cảnh để thấy rõ hành động. Với Pencil, bạn có thể phối một trong tám kiểu vẽ với bất kỳ góc máy nào.',
   'Choose a mood, duration and screen format. If you have no pictures yet, the assistant plans one for each shot. Choose a wide landscape, a distant Snow Night composition that emphasises scale, or a close-up of an action. Pair any of these with one of the eight Pencil styles.']],
  [['Kịch bản và chuyển động','Storyboard and motion'],
   ['Trợ lý vẽ đường đi trên ảnh để bạn chỉnh trước khi dựng phim. Thử kéo mũi tên trên cầu đá rồi bấm Chạy thử.',
    'The agent maps movement on a still so you can adjust it before rendering. Drag the arrow on the bridge, then press Preview.']],
  [['Chọn kỹ thuật cho từng cảnh','Choose the tools for each shot'],
   ['Trợ lý nhìn kỹ ảnh để nhận diện từng vật và chọn cách dựng. Trên đồi lau, ngọn cỏ đón gió, gốc bám đất, còn lối mòn phải giữ nguyên hình. Một lượt kiểm tra độc lập đối chiếu các lựa chọn với ảnh và yêu cầu của bạn.',
    'The assistant identifies objects in the picture and chooses how to animate each one. On a grassy ridge, the tips catch the wind, the roots stay planted and the trail must hold its shape. An independent review checks these choices against your picture and brief.']],
  [['Dựng thử chuyển động','Test the movement'],
   ['Trợ lý dựng thử đoạn khó ở kích thước xuất, đo hướng và tốc độ từng vùng, rồi xem ở tốc độ thật. Nếu lối mòn cũng uốn theo gió, trợ lý sửa vùng đó và kiểm lại cả phần cỏ đã làm tốt trước khi dựng toàn phim.',
    'The assistant renders a tricky passage at delivery size, measures direction and speed in each region and watches at normal speed. If the trail bends in the breeze, the assistant fixes it and checks the grass again before rendering the full film.']],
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
  ['objects',['Nhận diện đối tượng','Object recognition'],'Inventory · MotionPlan','ta-xua','frames/ta-xua-7.jpg',
   ['Hãy nhìn hai ly cà phê ở Tà Xùa. Khi lập kịch bản, trợ lý đánh dấu từng vật, ghi lại vị trí và cách vật đó chuyển động. Ly đi theo bàn tay, vành ly phải liền nét, còn hơi nóng được phép đổi hình. Mỗi phần cần một cách kiểm riêng.',
    'Look at the two cups in Tà Xùa. As the agent plans a shot, it identifies each object, records its position and decides how it should move. A cup follows the hand, its rim must stay intact and the steam can change shape. Each calls for a different check.']],
  ['proof',['Mây trôi hay máy quay đang lia?','Moving clouds or a camera pan?'],'Nanolize · OpenCV','ta-xua','boards/ta-xua/04.jpg',
   ['Lấy cảm hứng từ cách kiểm chuyển động của NVIDIA Nanolize, video-art dùng OpenCV để so từng cặp hình liên tiếp. Sau khi trừ phần dịch chuyển do máy quay, trợ lý đo xem mây có trôi đúng hướng và đúng nhịp đã định hay không. Để biết mây trông có tự nhiên không, vẫn cần xem cả đoạn ở tốc độ thật.',
    'Inspired by NVIDIA’s Nanolize, video-art uses OpenCV to compare consecutive frames. The assistant accounts for camera movement, then checks whether the clouds drift in the intended direction and at the planned speed. Watching the passage at normal speed still matters for judging how natural it feels.']],
  ['regression',['Bản sửa có tốt hơn?','Did the edit help?'],'Microsoft · agent-opt','fansipan','frames/fansipan-23.jpg',
   ['Lấy ý tưởng từ agent-opt, trợ lý giữ lại những cảnh từng có lỗi và chạy cùng phép kiểm trên cả hai bản. Trên cầu đá Fansipan, người đi ngang đã cử động thân trên rõ hơn. Tà áo che mất bàn chân nên vẫn cần một góc khác để kiểm tra bước chân.',
    'Borrowing an idea from agent-opt, the agent saves examples of past issues and runs the same check on both cuts. On the Fansipan bridge, the walker’s upper body moves more in the revised shot. The robe hides the feet, so judging foot placement would take another angle.']],
  ['planning',['Chia việc trước khi dựng','Planning the render'],'Google OR-Tools · CP-SAT','fansipan','boards/fansipan/05.jpg',
   ['Cảnh đơn giản dùng cách chọn sẵn có. Khi nhiều phương án cùng đạt yêu cầu hoặc nhiều cảnh phải chia sẻ tài nguyên, trợ lý đo thử từng phương án. Nếu có đủ số liệu và bộ giải OR-Tools, trợ lý dùng nó để tìm lịch dựng phù hợp với thời hạn, bộ nhớ và ngân sách.',
    'Simple shots use the built-in selector. When several options meet the brief or shots share resources, the assistant tests short samples. With enough measurements and OR-Tools available, it looks for a schedule that fits the deadline, memory limit and budget.']],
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
  const toReview=['objects','proof','regression','planning'].includes(toolsList[i][0])
  link.href=linkFilm(id)+(toReview?'#motion-review':'')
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
