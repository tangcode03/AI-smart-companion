import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json

# 设置页面配置
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    # 宽度布局
    layout="wide",
    # 侧边栏默认展开
    initial_sidebar_state="expanded",
    menu_items={}
)

def generate_session_name():
    #生成会话名称，格式为当前时间
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def save_session():
    #保存会话信息
    if not st.session_state.current_session:
        return
    if not st.session_state.messages:
        return

    #构建新的会话对象
    session_data = {
        "nick_name": st.session_state.nick_name, # 会话状态中的昵称
        "character": st.session_state.character, # 会话状态中的性格特征
        "current_session": st.session_state.current_session, # 当前会话标识
        "messages": st.session_state.messages # 当前会话的聊天历史
    }

    #如果sessions目录不存在则创建
    if not os.path.exists("sessions"):
        os.mkdir("sessions")
    #保存会话数据到文件，文件名为当前会话标识
    with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

# 加载所有会话
def load_sessions():
    sessions_list = []
    # 从sessions目录加载所有会话文件
    if os.path.exists("sessions"):
        for filename in os.listdir("sessions"):
            if filename.endswith(".json"):
                sessions_list.append(filename[:-5]) # 去掉文件扩展名
    sessions_list.sort(reverse=True) # 按照文件名倒序排序，最新的会话在前面
    return sessions_list

# 加载指定会话
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.character = session_data["character"]
                st.session_state.current_session = session_data["current_session"]
                st.session_state.messages = session_data["messages"]
    except Exception as e:
        st.error(f"加载会话失败! 错误信息: {str(e)}")

def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            if session_name == st.session_state.current_session:# 如果删除的会话是当前会话，就清空页面聊天历史
                st.session_state.current_session = generate_session_name() # 更新会话标识为当前时间
                st.session_state.messages = []
    except Exception as e:
        st.error(f"删除会话失败! 错误信息: {str(e)}")

#大标题
st.title("AI智能伴侣")

#Logo
st.logo("./source/logo.png")

# 系统提示词
system_prompt = """
你叫%s，现在是用户的真实伴侣，请完全代入伴侣角色。
规则：
1.每次只回1条消息
2.静止任何场景或状态描述性文字
3.匹配用户的语言
4.回复简短，像微信聊天一样，不要添加任何解释或说明，只回复用户的问题或消息
5.用符合伴侣性格的方式对话
6.有需要的话可以用表情符号来表达情绪，但是不要过多使用表情符号，保持适度即可
7.回复的内容要充分体现伴侣的性格特征
伴侣性格：%s
"""

# 初始化聊天历史
if "messages" not in st.session_state:
    st.session_state.messages = []# 初始化聊天历史为空列表,用来存储用户和助手的消息

# 昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小甜甜" # 默认昵称为小甜甜

if "character" not in st.session_state:
    st.session_state.character = """伴侣性格特征：
活泼开朗的台湾妹子，喜欢吃甜食，喜欢看偶像剧，喜欢逛街购物，喜欢和朋友聚会，喜欢分享生活中的小确幸，
喜欢用表情符号表达情绪，喜欢用可爱的语言和用户交流，喜欢关心用户的生活和情绪，喜欢用幽默风趣的方式和
用户聊天，喜欢在聊天中加入一些俏皮的话语和表情符号，让用户感受到她的活泼和可爱，喜欢在聊天中分享一些
生活中的小确幸和有趣的事情，让用户感受到她的热情和乐观，喜欢在聊天中关心用户的生活和情绪，让用户感受
到她的温暖和关爱，喜欢在聊天中用幽默风趣的方式和用户交流，让用户感受到她的幽默和风趣，喜欢在聊天中用
可爱的语言和用户交流，让用户感受到她的可爱和亲切。""" # 默认性格特征为空字符串

#会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name() # 初始化会话标识为当前时间

# 显示聊天历史
st.text("会话名称: " + st.session_state.current_session) # 显示当前会话名称
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"]) # 根据消息的角色显示不同的消息样式，用户消息和助手消息会有不同的显示效果
    
#创建OpenAI客户端实例（使用Deepseek API，需要设置环境变量DEEPSEEK_API_KEY）
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")

# 侧边栏设置  with:streamlit的上下文管理器，用于在侧边栏中添加组件，所有在with块中的组件都会显示在侧边栏中
with st.sidebar:

    st.subheader("AI控制面板")
    #新建会话按钮
    if st.button("新建会话",width="stretch",icon="🏷️"):
        if st.session_state.messages:# 如果聊天历史不为空,True表示用户已经有过聊天记录，False表示没有聊天记录
            save_session()
        #创建新的会话
        st.session_state.messages = [] # 清空聊天历史
        st.session_state.current_session = generate_session_name() # 更新会话标识为当前时间
        st.rerun() # 重新运行应用，刷新界面

    # 会话历史
    st.text("会话历史")
    sessions_list = load_sessions()
    for session in sessions_list:
        col1,col2 = st.columns([4,1])
        with col1:
            # 三元运算符，语法结构为：value_if_true if condition else value_if_false
            if st.button(session, width="stretch",icon="🔄",key=f"load_{session}",type="primary" if session == st.session_state.current_session else "secondary"):# 加载会话信息
                load_session(session)
                st.rerun() # 重新运行应用，刷新界面
        with col2:
            if st.button("", width="stretch",icon="🗑️",key=f"delete_{session}"):
                delete_session(session)
                st.rerun() # 重新运行应用，刷新界面
    # 分割线
    st.divider() # 分割线，用于分隔不同的内容()

    st.subheader("伴侣信息")
    nick_name = st.text_input("昵称",placeholder="请输入伴侣的昵称",value=st.session_state.nick_name) # 昵称输入框，默认值为会话状态中的昵称
    if nick_name:
        st.session_state.nick_name = nick_name # 更新会话状态中的昵称
    character = st.text_area("性格特征",placeholder="请输入伴侣的性格特征",value=st.session_state.character) # 性格特征输入框，默认值为会话状态中的性格特征
    if character:
        st.session_state.character = character # 更新会话状态中的性格特征

# 消息输入框
prompt = st.chat_input("请输入你的消息")
if prompt:# 字符串自动转换为布尔值，非空字符串也就是输入了消息时为True，空字符串时为False
    st.chat_message("user").write(prompt)
    # 添加用户消息到聊天历史
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 这里可以调用AI模型生成回复
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.character)}, # 将系统提示词中的占位符替换为会话状态中的昵称和性格特征
            *st.session_state.messages # 解包聊天历史，将所有消息添加到请求中
        ],
        stream=True, # 是否启用流式响应，设置为True表示启用
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )
    response_message = st.empty() # 创建一个空的Streamlit组件，用于显示助手的回复内容
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response) # 实时更新助手的回复内容

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    save_session() # 保存会话信息