<template>
  <div class="chat-container">
    <!-- 左侧历史记录栏 -->
    <aside class="sidebar">
      <!-- 1. 侧边栏头部 -->
      <div class="sidebar-header">
        <div class="sidebar-logo">
          <span class="sidebar-title">健知</span>
        </div>

        <!-- 新对话按钮 -->
        <el-button @click="createNewConversation()" class="new-chat-btn" type="primary" size="small" round>
          <el-icon :size="16">
            <Plus/>
          </el-icon>
          <span>新对话</span>
        </el-button>
      </div>

      <!-- 2. 搜索框 (带弹窗功能) -->
      <div class="sidebar-search">
        <el-popover
            v-model:visible="showSearchPopover"
            placement="bottom-start"
            :width="320"
            trigger="manual"
            popper-class="search-popover"
            @after-enter="searchHistory"
        >
          <!-- 弹窗内容：搜索结果列表 -->
          <template #default>
            <div class="search-result-list">
              <div
                  v-for="item in searchResults"
                  :key="item.historyId"
                  class="search-result-item"
                  @click="conversationLog(item.historyId, item.question)"
              >
                <div class="result-question">{{ item.question }}</div>
                <div class="result-title"> title:{{ item.title }}</div>
              </div>
              <div v-if="searchResults.length === 0" class="no-result">
                未找到相关记录
              </div>
            </div>
          </template>

          <!-- 触发弹窗的搜索框 -->
          <template #reference>
            <el-input
                v-model="searchKeyword"
                placeholder="搜索历史记录..."
                :prefix-icon="Search"
                size="small"
                clearable
                @keyup.enter="searchHistory"
            />
          </template>
        </el-popover>
      </div>

      <div class="history-label">最近对话</div>

      <!-- 3. 历史记录列表 -->
      <div class="history-list">
        <div
            v-for="(item, index) in historyList"
            :key="index"
            class="history-item"
            :class="{ active: item.active }"
            @click="conversationLog(item.historyId)"
        >
          <div class="history-content">
            <span class="history-title">{{ item.title }}</span>
            <span class="history-time">{{ item.time }}</span>
          </div>

          <!-- 历史记录操作菜单 -->
          <el-dropdown trigger="click" @command="(cmd) => handleCommand(cmd, item)">
            <el-icon :size="14" class="history-more" @click.stop>
              <MoreFilled/>
            </el-icon>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item :icon="Edit" command="rename">重命名对话</el-dropdown-item>
                <el-dropdown-item :icon="Share" command="share">分享此对话</el-dropdown-item>
                <el-dropdown-item :icon="Delete" command="delete" divided danger>删除对话</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- 4. 侧边栏底部用户信息 -->
      <div class="sidebar-footer">
        <el-dropdown trigger="click" placement="top-start" @command="handleUserCommand">
          <div class="user-info" style="cursor: pointer">
            <el-avatar :size="32" class="user-avatar">{{
                (displayNickname || '').charAt(0).toUpperCase()
              }}
            </el-avatar>
            <span class="user-name">{{ displayNickname || '' }}</span>
          </div>

          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item :icon="User" command="profile">个人资料</el-dropdown-item>
              <el-dropdown-item :icon="SwitchButton" command="logout" divided danger>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>

        <!-- Element Plus 弹窗组件 -->
        <el-dialog
            v-model="visible"
            title="编辑个人资料"
            width="400px"
            :close-on-click-modal="false"
            class="profile-dialog"
        >
          <div class="profile-content">
            <div class="avatar-wrapper" style="cursor: pointer">
              <el-avatar :size="140" class="avatar-placeholder">
                {{ displayNickname ? displayNickname.charAt(0).toUpperCase() : 'U' }}
              </el-avatar>
            </div>

            <div class="form-group">
              <label>昵称</label>
              <el-input v-model="form.displayNickname" placeholder="请输入昵称"/>
            </div>

            <div class="form-group">
              <label>用户名</label>
              <el-input :disabled="isName" v-model="form.username"/>
            </div>

            <div class="form-group">
              <label>邮箱号</label>
              <el-input :disabled="isEmail" v-model="form.email"/>
            </div>

            <p class="tips-text">你的个人资料有助于大家在群聊中认出你。</p>
          </div>

          <template #footer>
            <div class="dialog-footer">
              <el-button @click="handleCancel">取消</el-button>
              <el-button type="primary" class="save-btn" @click="handleUpdateSaveNickname">
                保存
              </el-button>
            </div>
          </template>
        </el-dialog>
      </div>
    </aside>

    <!-- 右侧主聊天区域 -->
    <main class="main-area">
      <!-- 顶部标题栏 -->
      <header class="chat-header">
        <div class="header-left">
          <el-icon :size="20" class="header-icon">
            <ChatLineSquare/>
          </el-icon>
          <span class="header-title">{{ activeTitle }}</span>
        </div>

        <div class="header-right">
          <el-tooltip content="清空对话" placement="bottom">
            <el-button @click="open" class="header-btn" :icon="Delete" circle size="small"/>
          </el-tooltip>
        </div>
      </header>

      <!-- 消息显示区域 -->
      <div class="message-area" ref="messageAreaRef">
        <div v-if="messages.length === 0" class="empty-state">
          <h2 class="empty-title">你好，{{ displayNickname }}</h2>
          <p class="empty-desc">有什么我可以帮助你的吗？</p>
          <div class="quick-prompts">
            <div
                v-for="(prompt, idx) in quickPrompts"
                :key="idx"
                class="prompt-chip"
                @click="question = prompt.text"
            >
              <el-icon :size="14">
                <Guide/>
              </el-icon>
              <span>{{ prompt.text }}</span>
            </div>
          </div>
        </div>

        <div
            v-for="(item, index) in messages"
            :key="index"
            class="message-item"
            :class="item.role"
        >
          <div class="message-body">
            <div class="message-bubble">
              <div class="message-content" v-html="renderMarkdown(item.content)"></div>
            </div>
          </div>
        </div>

        <div v-if="isButtonDisabled" class="message-item assistant">
          <div class="message-avatar">
            <el-avatar :size="36" class="ai-avatar">AI</el-avatar>
          </div>
          <div class="message-body">
            <div class="message-role-name">AI 助手</div>
            <div class="message-bubble typing-bubble">
              <span class="typing-dot"></span>
              <span class="typing-dot"></span>
              <span class="typing-dot"></span>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部输入区域 -->
      <footer class="input-area">
        <div class="input-wrapper">
          <div class="input-row">
            <el-input
                v-model="question"
                placeholder="请向健知提问..."
                class="chat-input"
                size="large"
                :disabled="isButtonDisabled"
                @keyup.enter="chat"
            >
              <template #suffix>
                <el-button
                    type="primary"
                    :icon="Top"
                    circle
                    size="small"
                    :disabled="isButtonDisabled || !question.trim()"
                    @click="chat"
                    class="send-btn"
                />
              </template>
            </el-input>
          </div>
          <p class="input-hint">AI 回答仅供参考，请核实重要信息</p>
        </div>
      </footer>
    </main>
  </div>
</template>

<script setup>

// 引入 MarkdownIt 库
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt()
const renderMarkdown = (content) => md.render(content || '')


//  createParser 的导入（eventsource-parser 库）
import {createParser} from "eventsource-parser";
//导入ref和getCurrentInstance()和生命周期函数
import {ref, getCurrentInstance, onMounted, reactive} from "vue";
//导入Element Plus
import {ElMessage, ElMessageBox, ElButton} from "element-plus";
//导入Element Plus图标
import {
  User,
  SwitchButton,
  ChatLineSquare,
  Plus,
  Search,
  MoreFilled,
  Top,
  Guide,
  Share,
  Delete,
  Edit,
} from "@element-plus/icons-vue";
//跳转路由
import {useRouter} from "vue-router";

//创建路由对象
let router = useRouter();


//定义保存用户输入的问题变量【默认值都为空】
let question = ref("");
//定义当前组件实例对象【用于获取当前组件实例对象】
let proxy = getCurrentInstance().proxy;
//定义接收用户名称、邮箱、用户ID的变量
let username = ref("")
let userId = ref("")

//定义保存聊天消息的对象
let messages = ref([])
//定义控制聊天按钮是否可以点击的变量
let isButtonDisabled = ref(false);
//定义控制邮箱是否禁用的变量
let isEmail = ref(true);
//定义控制昵称是否禁用的变量
let isName = ref(true);


//挂载函数【加载用户名、聊天历史记录菜单栏】
//取出当前用户的用户名【onMounted()函数---加载页面后自动执行的代码】
onMounted(() => {
  //获取当前用户的用户名
  getCurrentUser();
  let token = localStorage.getItem('token');
  // 判断token是否存在
  if (!token) {
    ElMessage.error('token不存在，请先登录');
    return;
  }
  //加载聊天历史记录菜单栏
  query_history_menu();
});

// ========== 左侧历史记录栏 ==========
//定义搜索历史记录变量
const searchKeyword = ref("");
//定义历史记录菜单栏变量
const historyList = ref([])
//定义选中的当前历史记录变量【默认为新对话状态】
const activeTitle = ref('新对话');

// ==================== 搜索相关状态 ====================
const showSearchPopover = ref(false)
const searchResults = ref([])


// =================自动滚动到底部=================
// 消息区域dom
const messageAreaRef = ref(null)
// 当前搜索命中的问题
const searchHighlightIndex = ref(-1)

function scrollToBottom() {
  setTimeout(() => {
    if (messageAreaRef.value) {
      messageAreaRef.value.scrollTop =
          messageAreaRef.value.scrollHeight
    }
  }, 50)
}


//=========定义历史记录菜单栏命令点击事件==========
const handleCommand = (command, item) => {
  if (command === 'rename') {
    //弹出内容框
    ElMessageBox.prompt('请重新命名', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      inputPattern: /\S+/,
      inputErrorMessage: '不能为空',
    }).then(({value}) => {//then发生在输入框确定时执行【value表示为输入框输入的问题】
      //仅修改当前历史记录的标题
      if (item.title === value) {
        ElMessage({
          type: 'warning',
          message: `已存在该名称`,
        })
      }
      //调用重命名函数
      updateConversation(item.historyId, value);

    }).catch(() => {//catch发生在输入框取消时执行
      ElMessage({
        type: 'info',
        message: '已取消修改',
      })
    })
  } else if (command === 'delete') {
    //弹出确认框
    ElMessageBox.confirm('是否确认删除当前历史对话记录?', '警告',
        {
          confirmButtonText: '确认',
          cancelButtonText: '取消',
          type: 'warning',
        }
    ).then(() => {
      //调用删除对话记录的函数【只取当前对话中的历史记录id】
      deleteConversation(item.historyId);
    }).catch(() => {
      ElMessage({
        type: 'info',
        message: '已取消删除',
      })
    })
  } else if (command === 'share')
      //弹出内容框
    ElMessageBox.prompt('请输入需要分享的邮箱号', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      inputPattern: /\S+/,
      inputErrorMessage: '不能为空',
    }).then(({value}) => {
      //调用分享对话记录的函数【只取当前对话中的历史记录id】
      shareConversation(item.historyId, value);
    }).catch(() => {
      ElMessage({
        type: 'info',
        message: '已取消分享',
      })
    })
}

//==========定义分享对话记录的函数==========
function shareConversation(historyId, email) {
  proxy.$axios({
    url: 'history/shareConversation',
    method: 'get',
    params: {
      historyId: historyId,
      email: email,
    }
  }).then(res => {
    let code = res.data.code;
    let message = res.data.message;
    if (code === 200)
      ElMessage.success(message)
  }).catch(err => {
    ElMessage.error(err.message);
  });
}

//==========定义消息顶部右上角按钮【清空对话】===========
const open = () => {
  //弹出确认框
  ElMessageBox.confirm(
      '是否确认清空当前对话界面，但是保存历史记录？',
      '警告',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'warning',
      }
  ).then(() => {
    //调用删除对话记录的函数【只取当前对话中的历史记录id】
    clearChat();
  }).catch(() => {
    ElMessage({
      type: 'info',
      message: '已取消清空',
    })
  })
}

//==========定义用户资料点击事件函数===========
const visible = ref(false);
// 定义表单数据对象
const form = reactive({
  displayNickname: '',
  username: '',
  email: ''
});


const handleUserCommand = (command) => {
  if (command === 'logout') {
    //打印用户ID和用户名
    console.log(`userId.value: ${userId.value}, username: ${username.value}`);
    proxy.$axios({
      url: 'users/deleteToken',
      method: 'delete',
      // params: {
      //   username: username.value,
      // }
    }).then(res => {
      console.log(res.data);
    }).catch(err => {
      console.log(err);
    }).finally(() => {
      //删除sessionStorage中的用户名和token
      localStorage.removeItem("token");
      sessionStorage.removeItem("username");
      sessionStorage.removeItem("email");
      //清理完成后，跳转到登录页面
      router.push("/");
    });
  } else if (command === 'profile') {
    //弹出个人资料弹窗
    visible.value = true;
  }
}


//==========定义获取用户资料，保存修改后的用户资料和弹窗关闭事件函数===========
const displayNickname = ref("");


// 获取当前用户资料的函数
const getCurrentUser = () => {
  username.value = sessionStorage.getItem("username");
  displayNickname.value = localStorage.getItem("displayNickname");
  proxy.$axios({
    url: 'users/getCurrentUser',
    method: 'get',
    params: {
      username: username.value,
    }
  }).then(res => {
    if (res.data.code === 200) {
      form.displayNickname = res.data.data.nickname;
      form.username = res.data.data.username;
      form.email = res.data.data.email;
    } else {
      ElMessage.error(res.data.message);
    }
  }).catch(err => {
    console.error(err);
  });
};

// 修改昵称的函数
function handleUpdateSaveNickname() {
  proxy.$axios({
    url: 'users/UpdateNickname',
    method: 'put',
    params: {
      nickname: displayNickname.value,
      displayNickname: form.displayNickname,
    }
  }).then(res => {
    if (res.data.code === 200) {
      // 修改成功，保存资料
      displayNickname.value = res.data.data;
      // 把displayNickname在localStorage中保存【修改后的】
      localStorage.setItem("displayNickname", displayNickname.value);
      ElMessage.success(res.data.message);
      //关闭弹窗
      visible.value = false;
    } else {
      ElMessage.error(res.data.message);
    }
  });
};

// 取消修改的函数
const handleCancel = () => {
  // 关闭弹窗
  visible.value = false;
};


// 定义快捷提示变量
const quickPrompts = ref([
  // 健身训练与减脂增肌
  {text: "新手想增肌，一周应该安排几次力量训练？"},
  {text: "为什么我天天跑步，体重却一点没降？"},
  {text: "深蹲时膝盖能不能超过脚尖？"},
  // 饮食与营养
  {text: "健身后多久吃蛋白质最合适？"},
  // 运动康复与损伤预防
  {text: "跑步后膝盖外侧疼，可能是髂胫束综合征吗？"},
  {text: "运动扭伤后，应该立刻冰敷还是热敷？"},
]);
//定义当前聊天的id变量
const currentChatId = ref(0); // 当前聊天的id变量


//================定义聊天函数==================
// 获取token
let token = ref(localStorage.getItem('token'));


//定义聊天函数
function chat() {
  const ChatQuestion = question.value.trim();
  if (!ChatQuestion) {
    ElMessage.warning('请输入内容');
    return;
  }
  // 定义fullContent变量，用于保存AI的回复内容
  let fullContent = '';

  //清空用户问题输入框
  question.value = '';

  messages.value.push({role: 'user', content: ChatQuestion});
  messages.value.push({role: 'assistant', content: '健知正在思考中……'});

  // 定义请求参数
  const params = new URLSearchParams({
    // 用户问题
    question: ChatQuestion,
    // 当前对话的id
    historyId: currentChatId.value,
    // 用户ID
    userId: userId.value,
  });


  // 打印token
  console.log(`token: ${token.value}`);
  if (!token.value) {
    ElMessage.error('token不存在，请先登录');
    return;
  }

  // 定义controller变量，用于控制请求的中断
  const controller = new AbortController(); // ✅ 完全自主控制生命周期

  // 定义parser变量，用于解析服务器返回的数据
  const parser = createParser({
    // 定义onEvent方法，用于处理服务器返回的数据
    onEvent(event) {
      try {
        // 解析服务器返回的数据
        const parsed = JSON.parse(event.data);
        if (parsed.content === '[DONE]') {
          saveConversation(ChatQuestion, fullContent);
          controller.abort(); // ✅ 主动中断，零重连可能
          return;
        }
        fullContent += parsed.content;
        // 更新AI消息内容
        messages.value[messages.value.length - 1].content = fullContent;
        // AI流式输出时自动滚动到底部
        scrollToBottom();
      } catch (e) {
        console.warn('解析失败:', e);
      }
    },
  });

// 定义fetch请求，用于发送请求并获取服务器返回数据
  fetch(`http://localhost:8000/chat/chat?${params.toString()}`, {
    headers: {Authorization: `Bearer ${token.value}`, Accept: 'text/event-stream'},
    signal: controller.signal,
  }).then((res) => {// 定义then方法，用于处理请求成功后的回调
    // 定义reader变量，用于读取服务器返回数据
    const reader = res.body.getReader();
    const decoder = new TextDecoder();

    // 定义pump函数，用于读取服务器返回数据并解析
    function pump() {
      reader.read().then(({done, value}) => {
        if (done) {
          return;
        }
        parser.feed(decoder.decode(value, {stream: true}));
        pump();
      }).catch(() => {
        console.log('SSE连接中断');
      }); // abort 时进入这里，静默处理
    }

    pump();
  }).catch((err) => {
    if (err.name !== 'AbortError') console.error('SSE错误:', err);
  });
}


//================定义历史记录菜单栏函数=================
function query_history_menu() {
  //通过封装的axios请求访问服务器中的queryHistoryMenu接口
  proxy.$axios({
    url: "history/queryHistoryMenu",
    method: "get",
    params: {
      username: username.value,
    }
  }).then(res => {
    //保存查询结果到historyList变量中
    historyList.value = res.data.data;
    //反转历史记录顺序
    historyList.value.reverse();
  })
}


//==============定义查询每一条详细对话记录函数===============
function conversationLog(historyId, keyword = '') {
  //传给服务器的historyId必须是parent_id=0的 id
  //保存当前聊天的id
  currentChatId.value = historyId;
  //通过封装的axios请求访问服务器中的conversationLog接口
  proxy.$axios({
    url: "history/conversationLog",
    method: "get",
    params: {
      historyId: historyId,
    }
  }).then(res => {
    //保存查询结果到messages变量中
    messages.value = res.data.data;

    // 如果来自搜索，则定位匹配的问题
    if (keyword) {
      const index = messages.value.findIndex(
          item =>
              item.role === 'user' &&
              item.content.includes(keyword)
      )
      if (index !== -1) {
        searchHighlightIndex.value = index
        setTimeout(() => {
          const dom =
              document.querySelectorAll('.message-item')[index]
          if (dom) {
            dom.scrollIntoView({
              behavior: 'smooth',
              block: 'center'
            })
            dom.classList.add('search-active')
            setTimeout(() => {
              dom.classList.remove('search-active')
            }, 3000)
          }
        }, 200)
      }
    }

    //如果有记录，就取出第一条记录的content作为activeTitle变量的值
    activeTitle.value = res.data.title;
    // //关闭弹窗
    // showSearchPopover.value=false;
    // //清空输入框
    // searchKeyword.value = '';
  })
}


//================创建新对话函数====================
function createNewConversation() {
  //清空当前聊天的id
  currentChatId.value = 0;
  //清空聊天记录
  messages.value = [];
  activeTitle.value = "新对话";
}


//================定义清空聊天界面函数================
function clearChat() {
  //清空聊天记录
  messages.value = [];
}


//===============定义保存对话记录函数================
function saveConversation(question, answer) {
  //通过封装的axios请求访问服务器中的saveConversation接口
  proxy.$axios({
    url: "chat/saveConversation",
    method: "post",
    //请求参数需要转为json格式才能传回fast框架下的服务器
    data: {
      question: question,
      username: username.value,
      parentId: currentChatId.value,
      answer: answer,
    }
  }).then(res => {//请求成功后的回调函数
    //如果currentChatId=0，说明是新的对话，把服务器中返回的history_id赋值给它
    if (currentChatId.value === 0) {
      currentChatId.value = res.data.data;
    }
    //再重新加载历史记录菜单栏
    query_history_menu();
  })
}


//==============定义删除对话记录函数================
function deleteConversation(historyId) {
  //通过封装的axios请求访问服务器中的deleteConversation接口
  proxy.$axios({
    url: "history/deleteConversation",
    method: "delete",
    //请求参数需要转为json格式才能传回fast框架下的服务器
    data: {
      historyId: Number(historyId),
    }
  }).then(res => {
    if (res.data.code === 200) {
      //如果删除的是当前对话的记录，就清空当前对话的记录
      if (historyId === currentChatId.value) {
        messages.value = [];
        currentChatId.value = 0;
        activeTitle.value = "新对话";
      }
      //提示成功信息
      ElMessage.success("删除成功");
    } else {
      //提示失败信息
      ElMessage.error("删除失败");
    }
    //重新加载历史记录菜单栏
    query_history_menu();
  })
}


//=============定义重命名对话记录菜单栏函数================

function updateConversation(historyId, value) {
  //通过封装的axios请求访问服务器中的updateConversation接口
  proxy.$axios({
    url: "history/updateConversation",
    method: "put",
    //请求参数需要转为json格式才能传回fast框架下的服务器
    data: {
      historyId: Number(historyId),
      value: value,
    }
  }).then(res => {
    if (res.data.code === 200) {
      //提示成功信息
      ElMessage.success("修改成功");
      //更新菜单栏
      query_history_menu();
    } else {
      //提示失败信息
      ElMessage.error("修改失败");
    }
  })
}


//=============定义搜索历史记录的函数==============
const searchHistory = () => {
  if (searchKeyword.value.trim() === "") {
    showSearchPopover.value = false
    ElMessage.warning("请输入搜索内容");
    return
  }
  //通过封装的axios请求访问服务器中的searchHistory接口
  proxy.$axios({
    url: "history/searchHistory",
    method: "get",
    //请求参数需要转为json格式才能传回fast框架下的服务器
    params: {
      searchKeyword: searchKeyword.value,
    }
  }).then(res => {
    let message = res.data.message;
    let data = res.data.data;
    let code = res.data.code;
    //如果搜索成功则调用查询某一条对话详细记录的函数
    if (code === 200) {
      //将后端返回的数据存入列表用于后续渲染选择框【返回的是模糊查询后的结果】
      searchResults.value = data;
      //显示选择框
      showSearchPopover.value = true
    } else {
      ElMessage.error(message);
    }
  });
}


</script>


<style scoped>
/* ========== 全局变量 ========== */
:root {
  --sidebar-width: 280px;
  --sidebar-bg: #f1f5f9;
  --sidebar-hover: #cbd5e1;
  --sidebar-active: #cbd5e1;
  --primary: #000000;
  --primary-light: #818cf8;
  --primary-bg: rgba(99, 102, 241, 0.08);
  --user-bubble: #64748b;
  --ai-bubble: #f1f5f9;
  --text-primary: #1e293b;
  --text-secondary: #64748b;
  --border-color: #e2e8f0;
  --bg-main: #ffffff;
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.08), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -4px rgba(0, 0, 0, 0.04);
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-xl: 20px;
}

/* 搜索结果列表样式 */
.search-result-list {
  max-height: 300px;
  overflow-y: auto;
}

.search-result-item {
  padding: 10px 12px;
  cursor: pointer;
  border-radius: 6px;
  transition: background-color 0.2s ease;
}

.search-result-item:hover {
  background-color: #f5f5f5;
}

.result-title {
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.result-id {
  font-size: 12px;
  color: #999;
}

.no-result {
  padding: 20px;
  text-align: center;
  color: #999;
  font-size: 14px;
}

/* ========== 整体布局 ========== */
.chat-container {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  background: #f8fafc;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

/* ========== 左侧边栏 ========== */
.sidebar {
  width: 280px;
  min-width: 280px;
  height: 100vh;
  background: var(--sidebar-bg);
  display: flex;
  flex-direction: column;
  border-right: 1px solid #e2e8f0;
  user-select: none;
  overflow: hidden; /* 新增：收起时隐藏内容 */
  transition: width 0.2s ease; /* 新增：平滑过渡动画 */
}

/* 收起按钮样式 */
.sidebar-toggle {
  padding: 8px 12px;
  cursor: pointer;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748b;
}

.sidebar-toggle:hover {
  color: #3b82f6;
  background: #f8fafc;
}

.sidebar-header {
  padding: 20px 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  border-bottom: 1px solid #e2e8f0;
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #1e293b;
}

.sidebar-title {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.5px;
  color: #1e293b;
}

.new-chat-btn {
  width: 100%;
  background: #333333 !important; /* 纯深灰背景 */
  color: #ffffff !important; /* 强制白色文字 */
  border: none !important;
  font-weight: 500;
  height: 38px;
  transition: all 0.3s ease;
}

/* 鼠标悬停时稍微变浅一点，增加交互感 */
.new-chat-btn:hover {
  background: #555555 !important;
}

.sidebar-search {
  padding: 12px 16px;
}

.sidebar-search :deep(.el-input__wrapper) {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  box-shadow: none;
  transition: all 0.2s;
}

.sidebar-search :deep(.el-input__wrapper:hover) {
  background: #fff;
  border-color: #cbd5e1;
}

.sidebar-search :deep(.el-input__wrapper.is-focus) {
  background: #fff;
  border-color: var(--primary);
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
}

.sidebar-search :deep(.el-input__inner) {
  color: #1e293b;
}

.sidebar-search :deep(.el-input__inner::placeholder) {
  color: #94a3b8;
}

.sidebar-search :deep(.el-input__prefix) {
  color: #94a3b8;
}

/* 最近对话 - 极简风格标题 */
.history-label {
  padding: 0 20px; /* 左右留白，与列表对齐 */
  margin-top: 24px; /* 距离搜索框远一点，制造呼吸感 */
  margin-bottom: 12px; /* 距离列表近一点，产生关联感 */

  font-size: 12px; /* 小字号，精致 */
  font-weight: 400; /* 半粗体，清晰但不厚重 */
  color: #9ca3af; /* 冷灰色，比纯黑更高级 */
  letter-spacing: 1px; /* 增加字间距，这是"大气"的关键 */

  /* 防止文字被选中，让它看起来更像装饰 */
  user-select: none;
}

/* 历史记录列表 */
.history-list {
  flex: 1;
  overflow-y: auto;
  padding: 4px 12px;
  scroll-behavior: smooth;
}

.history-list::-webkit-scrollbar {
  width: 4px;
}

.history-list::-webkit-scrollbar-track {
  background: transparent;
}

.history-list::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 4px;
}

.history-list::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  margin-bottom: 2px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #334155;
  position: relative;
}

.history-item:hover {
  background: var(--sidebar-hover);
  color: #1e293b;
}

.history-item:hover .history-more {
  opacity: 1;
}

.history-item.active {
  background: var(--sidebar-active);
  color: #1e293b;
}

.history-item.active .history-icon {
  color: var(--primary);
}

.history-icon {
  flex-shrink: 0;
  color: #64748b;
  transition: color 0.2s;
}

.history-content {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.history-title {
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.history-time {
  font-size: 11px;
  color: #94a3b8;
}

.history-more {
  flex-shrink: 0;
  opacity: 0;
  transition: opacity 0.2s;
  color: #94a3b8;
  cursor: pointer;
}

.history-more:hover {
  color: #1e293b;
}

/* 侧边栏底部用户信息 */
.sidebar-footer {
  padding: 14px 16px;
  border-top: 1px solid #e2e8f0;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  background: #333333 !important;
  color: #fff;
  font-weight: 600;
  font-size: 14px;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #1e293b;
}

/*个人资料弹窗 */
/* 头像区域样式 */
.avatar-wrapper {
  display: flex;
  justify-content: center;
  margin-bottom: 30px;
  position: relative;
}

.avatar-placeholder {
  width: 80px;
  height: 80px;
  background-color: rgba(0, 0, 0, 0.5);
  border-radius: 50%;
  color: white;
  font-size: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 表单样式 */
.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

/* 提示文字 */
.tips-text {
  text-align: center;
  font-size: 12px;
  color: #999;
  margin-top: 10px;
  margin-bottom: 0;
}

/* 按钮样式复刻 */
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.save-btn {
  background-color: #333 !important; /* 截图中的黑色/深灰色按钮 */
  border-color: #333 !important;
  color: white !important;
}

.save-btn:hover {
  background-color: #555 !important;
  border-color: #555 !important;
}

/* 覆盖 Element Dialog 默认样式以更像截图 */
:deep(.el-dialog__header) {
  text-align: left;
  padding-bottom: 10px;
  border-bottom: none;
}

:deep(.el-dialog__title) {
  font-size: 18px;
  font-weight: bold;
}

/* ========== 右侧主区域 ========== */
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  background: var(--bg-main);
}

/* 顶部标题栏 */
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-icon {
  color: var(--primary);
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-btn {
  color: var(--text-secondary) !important;
  border: 1px solid var(--border-color) !important;
  transition: all 0.2s;
}

.header-btn:hover {
  color: #ef4444 !important;
  border-color: #fecaca !important;
  background: #fef2f2 !important;
}

/* 消息显示区域 */
.message-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  scroll-behavior: smooth;
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
}

.message-area::-webkit-scrollbar {
  width: 6px;
}

.message-area::-webkit-scrollbar-track {
  background: transparent;
}

.message-area::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}

.message-area::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}


/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 8px;
  padding: 40px 20px;
}

.empty-icon {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: var(--primary-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12px;
  color: var(--primary);
}

.empty-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.empty-desc {
  font-size: 15px;
  color: var(--text-secondary);
  margin: 0 0 20px;
}

.quick-prompts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
  max-width: 500px;
}

.prompt-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 20px;
  border: 1px solid var(--border-color);
  background: #fff;
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: var(--shadow-sm);
}

.prompt-chip:hover {
  border-color: #999999; /* 悬停时边框变深灰 */
  color: #000000; /* 文字变纯黑，增强对比 */
  transform: translateY(-1px); /* 微微上浮，保留这个灵动的交互感 */
  box-shadow: var(--shadow-md); /* 阴影可以保留，增加立体感 */
}

/* 消息项 */
.message-item {
  display: flex;
  gap: 16px; /* 稍微增加头像和气泡的间距 */
  margin-bottom: 10px;
  animation: messageIn 0.3s ease;
}

@keyframes messageIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-item.user {
  flex-direction: row-reverse;
}

.message-item.user .message-body {
  align-items: flex-end;
}

.message-item.user .message-role-name {
  text-align: right;
}

.message-avatar {
  flex-shrink: 0;
  margin-top: 4px;
}

.message-avatar :deep(.el-avatar) {
  /* 头像阴影稍微柔和一点 */
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.ai-avatar {
  background: #888888 !important; /* 中灰色背景，比用户头像浅一点 */
  color: #fff !important;
  font-weight: 600;
  font-size: 14px;
}

.message-body {
  display: flex;
  flex-direction: column;
  gap: 6px; /* 增加名字和气泡的间距 */
  max-width: 75%; /* 稍微放宽一点宽度限制 */
}

.message-role-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  padding: 0 4px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.message-bubble {
  padding: 10px 16px; /* 增加内边距，让气泡更饱满 */
  border-radius: 20px; /* 核心修改：加大圆角，更圆润 */
  line-height: 1.65; /* 增加行高，阅读更舒适 */
  font-size: 14px;
  word-break: break-word;
  position: relative;
  border: none; /* 去掉生硬的边框 */
  min-height: auto; /* 让高度自适应内容 */
}

.message-item.user .message-bubble {
  background: #d1dbe7; /* 深灰色背景 */
  color: #000000; /* 白色文字 */
  border-bottom-right-radius: 6px; /* 保留小尾巴的切角感 */
  /* 核心修改：使用柔和的黑色弥散阴影 */
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.message-item.assistant .message-bubble {
  background: #fff;
  color: var(--text-primary);
  border-bottom-left-radius: 6px; /* 保留小尾巴的切角感 */
  /* 核心修改：去掉灰色边框，改用柔和阴影 */
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(241, 245, 249, 0.6); /* 边框颜色更淡一点 */
}

/* 在你的 style 标签中添加 */

.message-content {
  /* 确保容器本身没有多余 padding */
  width: 100%;
}

/* ⭐ 核心代码：去除 markdown 生成标签的默认间距 */
.message-content :deep(p) {
  margin: 0; /* 去掉段落上下间距 */
  line-height: 1.6; /* 保持行高舒适 */
}

.message-content :deep(ul),
.message-content :deep(ol) {
  margin: 0;
  padding-left: 20px; /* 保留一点左缩进，否则列表点会贴边 */
}

/* 如果有多段话，希望段与段之间有点空隙，可以只保留底部 margin */
.message-content :deep(p + p) {
  margin-top: 10px;
}

/* 打字动画 */
.typing-bubble {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 18px !important;
}

.typing-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #94a3b8;
  animation: typingBounce 1.4s infinite ease-in-out;
}

.typing-dot:nth-child(1) {
  animation-delay: 0s;
}

.typing-dot:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typingBounce {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-6px);
    opacity: 1;
  }
}

/* 底部输入区域 */
.input-area {
  padding: 16px 24px 20px;
  background: #fff;
  border-top: 1px solid var(--border-color);
  flex-shrink: 0;
}

.input-wrapper {
  max-width: 900px;
  margin: 0 auto;
}

.input-row {
  display: flex;
  align-items: center;
}

.chat-input :deep(.el-input__wrapper) {
  border-radius: 24px;
  padding: 6px 16px;
  background: #f8fafc;
  border: 2px solid transparent;
  box-shadow: var(--shadow-sm);
  transition: all 0.3s ease;
}

.chat-input :deep(.el-input__wrapper:hover) {
  background: #f1f5f9;
}

.chat-input :deep(.el-input__wrapper.is-focus) {
  border-color: var(--primary);
  background: #fff;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.chat-input :deep(.el-input__inner) {
  font-size: 14px;
  color: var(--text-primary);
}

.chat-input :deep(.el-input__inner::placeholder) {
  color: #94a3b8;
}

.send-btn {
  background: #333333 !important;
  border: none !important;
  transition: all 0.3s ease;
}

.send-btn:hover {
  background: #555555 !important;
}

.send-btn.is-disabled {
  background: #cbd5e1 !important;
  transform: none !important;
  box-shadow: none !important;
}

.input-hint {
  text-align: center;
  font-size: 11px;
  color: #94a3b8;
  margin: 8px 0 0;
}


</style>
