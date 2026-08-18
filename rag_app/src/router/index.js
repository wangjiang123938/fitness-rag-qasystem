//引入路由配置文件
import {createRouter, createWebHistory} from "vue-router";

//配置路由
const routes = [
    {
        //一个也暖白的访问路径就是一个js对象，至少包含两个属性：path，component
        path: '/',//访问路径，和服务器的请求路径访问规则一致
        //一步到位，不需要再在上面引入组件，会自动引入
        component: () => import('../components/login.vue'),//访问组件
        meta: { isLogin: false }
    },
    {
        //跳转到注册页面
        path: '/register',
        component: () => import('../components/register.vue'),
        meta: { isLogin: false }
    },
    {
        //跳转到问答页面
        path: '/chat',
        component: () => import('../components/Chat.vue'),
        meta: { isLogin: true }
    },
    {
        //测试
        path: '/test',
        component: () => import('../components/test.vue'),
    },
]


//设置路由模式为history模式 --- 默认为hash模式【访问路径中有一个#】
const router = createRouter({
    history: createWebHistory(),
    routes
})



//导出路由对象【实例】
export default router

