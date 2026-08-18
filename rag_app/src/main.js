import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

//创建应用对象
const app = createApp(App)

//激活路由
import router from './router'//引入路由对象
app.use(router)//注册路由对象【必须在app.mount()之前进行】



//===========axios全局配置============
//导入axios包
import axios from 'axios'
//服务器请求路径公共部分
axios.defaults.baseURL = 'http://localhost:8000/'
//post请求发送json数据给服务器
axios.defaults.headers.post['Content-Type'] = 'application/json'
//put请求发送json数据给服务器
axios.defaults.headers.put['Content-Type'] = 'application/json'
axios.interceptors.request.use(
    function (config) {
        // 1. 从 localStorage 中获取 token
        // 注意：这里的 'token' 必须和你登录成功后保存时的 key 名称一致
        const token = localStorage.getItem('token');
        // 2. 如果 token 存在，则将其添加到请求头中
        if (token) {
            // 标准格式通常是 'Bearer ' + token，注意 Bearer 后面有个空格
            config.headers.Authorization = 'Bearer ' + token;
        }
        // 3. 必须返回 config，否则请求会发不出去
        return config;
    },
    function (error) {
        // 对请求错误做些什么
        return Promise.reject(error);
    }
);
//挂载axios，使用对象$axios替代原生的axios
app.config.globalProperties.$axios = axios


//===============通过导航守卫进行未登录拦截==================
router.beforeEach((to, from, next) => {
  //to:去哪里
  //from:来自哪里
  //next:是否允许跳转【是否放行处理】
  //先判断当前页面是否需要登录【不需要登录的页面类似与开放页面直接放行】
  if (to.meta.isLogin) {
    //取出sessionStorage中的用户名username
    let token = localStorage.getItem('token');
    //判断登陆页面中用户是否登录---浏览器中是否有数据，有数据则放行，没数据则拦截【拦截让它返回登录界面】
    if (token){
      //放行
      next()
    } else{
      //拦截---返回登录界面
      next('/')
    }
  } else {
    //放行
    next()
  }
})


//==========引入element-plus全局配置【注册element-plus】==========
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
app.use(ElementPlus)

// =============Markdown 配置==================
import { marked } from 'marked'
import DOMPurify from 'dompurify'

//  Markdown 配置
marked.setOptions({
  breaks: true,    // 支持换行
  gfm: true,       // GitHub 风格
  smartLists: true,
  smartypants: false
})

// Markdown 正则处理
function normalizeMarkdown(text) {
  return text
    .replace(/(#{1,6} )/g, '\n$1')
    .replace(/- /g, '\n- ')
}

// 全局 markdown 渲染方法
function renderMarkdown(text) {
  if (!text) return ''
  const rawHtml = marked.parse(normalizeMarkdown(text))
  return DOMPurify.sanitize(rawHtml)
}
app.config.globalProperties.$renderMarkdown = renderMarkdown


//写在最后
app.mount('#app')//挂载app对象到HTML页面上，使得组件生效【可以通过代码直接操作组件状态】
