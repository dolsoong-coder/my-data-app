# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import tweepy
import requests  # 'requests' 라이브러리를 직접 가져옵니다.

# --- 1. 설정 ---
# secrets.toml 파일에서 X_BEARER_TOKEN 값을 안전하게 가져옵니다.
X_BEARER_TOKEN = st.secrets["X_BEARER_TOKEN"]


# --- 2. 웹사이트 화면 구성 ---

st.title("나만의 데이터 수집기 💻 (최종본)")

keyword = st.text_input("아주르 프로밀리아")

if st.button("X(트위터)에서 데이터 수집하기"):
    
    with st.spinner('데이터를 수집하는 중입니다... 잠시만 기다려주세요.'):
        try:
            # ==================================================================
            # ★★★ SSL 인증서 문제 해결을 위한 핵심 코드 ★★★
            # 1. 특별한 '연결 통로(Session)'를 만듭니다.
            session = requests.Session()
            # 2. 이 통로를 지날 때는 '신분증 검사'를 하지 말라고 설정합니다.
            session.verify = False

            # 3. Tweepy 클라이언트를 만들 때, 우리가 만든 특별한 통로를 사용하라고 지정합니다.
            #    (직접적인 방법이 없어서, Tweepy의 내부 속성에 직접 할당합니다.)
            client = tweepy.Client(bearer_token=X_BEARER_TOKEN)
            client.session = session
            # ==================================================================

            response = client.search_recent_tweets(
                query=keyword,
                tweet_fields=["id", "text", "created_at", "lang", "author_id", "public_metrics"],
                max_results=100
            )
            
            if not response.data:
                st.warning("검색된 트윗이 없습니다. 다른 키워드로 시도해보세요.")
            else:
                tweets_list = []
                for tweet in response.data:
                    tweets_list.append({
                        '작성일': tweet.created_at,
                        '아이디': tweet.author_id,
                        '트윗 내용': tweet.text,
                        '좋아요 수': tweet.public_metrics.get('like_count', 0),
                        '리트윗 수': tweet.public_metrics.get('retweet_count', 0),
                    })
                df = pd.DataFrame(tweets_list)

                st.success(f"'{keyword}'에 대한 트윗 {len(df)}개를 성공적으로 수집했습니다!")
                st.dataframe(df)

                @st.cache_data
                def convert_df_to_csv(df):
                    return df.to_csv(index=False).encode('utf-8-sig')

                csv = convert_df_to_csv(df)

                st.download_button(
                    label="엑셀(CSV) 파일로 다운로드",
                    data=csv,
                    file_name=f'{keyword}_tweets.csv',
                    mime='text/csv',
                )

        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
