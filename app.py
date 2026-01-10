"""
LP Banner Generator - Streamlit Application
"""

import streamlit as st
import logging
import os
import subprocess
import shutil
from pathlib import Path
from typing import List, Optional
import traceback

from src.utils import (
    load_env, generate_run_id, validate_url, get_run_dir, ensure_dir, get_banner_filename
)
from src.schema import BannerSpec, RunMetadata
from src.scraper import scrape_lp
from src.text_ai import TextAI
from src.banner_specs import generate_banner_specs, generate_vertical_specs, save_banner_spec
from src.image_client import ImageClient, create_vertical_expansion_prompt, select_reference_images
from src.renderer import render_banner
from src.evaluator import BannerEvaluator
from src.storage import get_storage_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_env()

# Install Playwright browsers on first run (for Streamlit Cloud)
@st.cache_resource
def ensure_playwright_installed():
    """Ensure Playwright browsers are installed"""
    import sys
    try:
        logger.info("Installing Playwright browsers...")
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        logger.info("Playwright chromium installed successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to install Playwright: {e}")
        st.warning("⚠️ Playwright installation issue - some features may not work correctly")
        return False

# Install on startup
ensure_playwright_installed()

# Page config
st.set_page_config(
    page_title="LP Banner Generator",
    page_icon="🎨",
    layout="wide"
)

# Initialize session state
if 'run_id' not in st.session_state:
    st.session_state.run_id = None
if 'banners' not in st.session_state:
    st.session_state.banners = []
if 'lp_data' not in st.session_state:
    st.session_state.lp_data = None
if 'concepts' not in st.session_state:
    st.session_state.concepts = []
if 'selected_banners' not in st.session_state:
    st.session_state.selected_banners = []
if 'vertical_banners' not in st.session_state:
    st.session_state.vertical_banners = []


def main():
    """Main application"""

    st.title("🎨 LP Banner Generator")
    st.markdown("LP URLから広告バナーを自動生成します")

    # Sidebar for settings
    with st.sidebar:
        st.header("設定")

        operator = st.text_input(
            "実行者",
            value=st.session_state.get('operator', ''),
            placeholder="名前を入力"
        )
        st.session_state.operator = operator

        case_name = st.text_input(
            "案件名（任意）",
            value=st.session_state.get('case_name', ''),
            placeholder="案件名"
        )
        st.session_state.case_name = case_name

        st.divider()

        st.subheader("高度な設定")

        # プリセット選択
        preset = st.selectbox(
            "プリセット",
            ["カスタム", "高速（評価なし）", "標準（10枚）", "多め（20枚）"],
            help="よく使う設定を選択できます"
        )

        # プリセットに応じた初期値
        if preset == "高速（評価なし）":
            default_candidates = 2
            default_final = 1
            default_evaluation = False
        elif preset == "標準（10枚）":
            default_candidates = 1
            default_final = 1
            default_evaluation = False
        elif preset == "多め（20枚）":
            default_candidates = 15
            default_final = 10
            default_evaluation = True
        else:  # カスタム
            default_candidates = st.session_state.get('num_candidates', 3)
            default_final = st.session_state.get('num_final_concepts', 1)
            default_evaluation = st.session_state.get('enable_evaluation', True)

        num_candidates = st.number_input(
            "コンセプト候補数",
            min_value=2,
            max_value=15,
            value=default_candidates,
            disabled=(preset != "カスタム")
        )

        num_final_concepts = st.number_input(
            "最終コンセプト数",
            min_value=1,
            max_value=10,
            value=default_final,
            disabled=(preset != "カスタム")
        )

        st.session_state.num_candidates = num_candidates
        st.session_state.num_final_concepts = num_final_concepts

        st.divider()

        st.subheader("評価設定")

        enable_evaluation = st.checkbox(
            "バナー評価を実行",
            value=default_evaluation,
            disabled=(preset != "カスタム"),
            help="オフにすると生成速度が速くなりますが、スコアは表示されません"
        )
        st.session_state.enable_evaluation = enable_evaluation

    # Main content tabs
    tab1, tab2 = st.tabs(["新規生成", "縦長展開"])

    with tab1:
        generate_screen()

    with tab2:
        vertical_screen()


def generate_screen():
    """Screen A: Generate 20 banners"""

    st.header("1. LP情報の入力")

    # Input form
    col1, col2 = st.columns([3, 1])

    with col1:
        lp_url = st.text_input(
            "LP URL",
            placeholder="https://example.com/lp",
            value=st.session_state.get('lp_url', '')
        )

    with col2:
        generate_button = st.button(
            "生成開始",
            type="primary",
            use_container_width=True,
            disabled=not st.session_state.get('operator')
        )

    if not st.session_state.get('operator'):
        st.warning("サイドバーで実行者名を入力してください")

    # Generate banners
    if generate_button:
        if not validate_url(lp_url):
            st.error("有効なURLを入力してください")
            return

        st.session_state.lp_url = lp_url

        with st.spinner("バナーを生成中..."):
            try:
                success = generate_banners_workflow(
                    lp_url,
                    st.session_state.operator,
                    st.session_state.case_name,
                    st.session_state.num_candidates,
                    st.session_state.num_final_concepts
                )

                if success:
                    banner_count = len(st.session_state.get('banners', []))
                    st.success(f"✅ {banner_count}枚のバナーを生成しました！")
                    st.rerun()
                else:
                    st.error("バナー生成に失敗しました")

            except Exception as e:
                st.error(f"エラーが発生しました: {str(e)}")
                logger.error(f"Generation error: {traceback.format_exc()}")

    # Display results
    if st.session_state.lp_data:
        st.header("2. 抽出結果")

        with st.expander("LP情報", expanded=False):
            lp_data = st.session_state.lp_data

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("基本情報")
                st.write(f"**タイトル:** {lp_data.title}")
                st.write(f"**説明:** {lp_data.description}")

            with col2:
                st.subheader("スクリーンショット")
                if Path(lp_data.screenshot_path).exists():
                    st.image(lp_data.screenshot_path, width=300)

            st.subheader("見出し")
            for i, heading in enumerate(lp_data.headings[:5], 1):
                st.write(f"{i}. {heading}")

    if st.session_state.concepts:
        with st.expander("採用コンセプト", expanded=False):
            for concept in st.session_state.concepts:
                st.write(f"**コンセプト {concept.concept_id}**")
                st.write(f"- 訴求角度: {concept.angle}")
                st.write(f"- ターゲット: {concept.target}")
                st.write(f"- 見出し: {concept.headline}")
                st.write(f"- 補足: {concept.subcopy}")
                st.write(f"- CTA: {concept.cta}")
                st.divider()

    if st.session_state.banners:
        banner_count = len(st.session_state.banners)
        st.header(f"3. 生成されたバナー ({banner_count}枚)")

        # Sort options
        sort_by = st.selectbox(
            "並び替え",
            ["スコア順（降順）", "コンセプトID順", "テンプレートID順"],
            index=0
        )

        banners = st.session_state.banners.copy()

        if sort_by == "スコア順（降順）":
            banners.sort(key=lambda x: x.total_score or 0, reverse=True)
        elif sort_by == "コンセプトID順":
            banners.sort(key=lambda x: (x.concept_id, x.template_id))
        elif sort_by == "テンプレートID順":
            banners.sort(key=lambda x: (x.template_id, x.concept_id))

        # Display banners in grid
        cols_per_row = 4
        for i in range(0, len(banners), cols_per_row):
            cols = st.columns(cols_per_row)

            for j, col in enumerate(cols):
                if i + j < len(banners):
                    banner = banners[i + j]

                    with col:
                        display_banner_card(banner)


def display_banner_card(spec: BannerSpec):
    """Display a banner card with checkbox"""

    if spec.output_path and Path(spec.output_path).exists():
        # クリックで拡大表示
        if st.button("🔍", key=f"zoom_{spec.concept_id}_{spec.template_id}", help="拡大表示"):
            st.session_state[f"show_modal_{spec.concept_id}_{spec.template_id}"] = True

        st.image(spec.output_path, use_container_width=True)

        # モーダル風の拡大表示
        if st.session_state.get(f"show_modal_{spec.concept_id}_{spec.template_id}", False):
            with st.expander(f"🔍 C{spec.concept_id:02d}_{spec.template_id} - 拡大表示", expanded=True):
                st.image(spec.output_path, use_container_width=False)

                # 詳細情報
                st.markdown(f"**コンセプトID**: {spec.concept_id}")
                st.markdown(f"**テンプレート**: {spec.template_id}")
                st.markdown(f"**見出し**: {spec.headline}")
                st.markdown(f"**補足**: {spec.subcopy}")
                st.markdown(f"**CTA**: {spec.cta}")

                if spec.scores:
                    st.markdown(f"**総合スコア**: {spec.total_score}/30")
                    st.markdown(
                        f"- クリック誘導力: {spec.scores['click_score']}/10\n"
                        f"- 視覚的インパクト: {spec.scores['visual_score']}/10\n"
                        f"- メッセージ伝達力: {spec.scores['message_score']}/10"
                    )

                if st.button("閉じる", key=f"close_modal_{spec.concept_id}_{spec.template_id}"):
                    st.session_state[f"show_modal_{spec.concept_id}_{spec.template_id}"] = False
                    st.rerun()

        # Checkbox for selection
        is_selected = spec in st.session_state.selected_banners
        selected = st.checkbox(
            "選択",
            value=is_selected,
            key=f"select_{spec.concept_id}_{spec.template_id}"
        )

        if selected and not is_selected:
            st.session_state.selected_banners.append(spec)
        elif not selected and is_selected:
            st.session_state.selected_banners.remove(spec)

        # Info
        st.caption(f"C{spec.concept_id:02d}_{spec.template_id}")

        if spec.scores:
            total = spec.total_score
            st.caption(f"スコア: {total}/30")
            st.caption(
                f"C:{spec.scores['click_score']} "
                f"V:{spec.scores['visual_score']} "
                f"M:{spec.scores['message_score']}"
            )
    else:
        st.error("画像が見つかりません")


def vertical_screen():
    """Screen B: Generate vertical banners"""

    st.header("縦長バナー展開")

    if not st.session_state.selected_banners:
        st.info("新規生成タブでバナーを選択してください")
        return

    st.write(f"**選択中:** {len(st.session_state.selected_banners)}枚")

    # Size selection
    st.subheader("生成サイズ")

    col1, col2 = st.columns(2)

    with col1:
        size_9x16 = st.checkbox("1080×1920 (9:16)", value=True)

    with col2:
        size_4x5 = st.checkbox("1080×1350 (4:5)", value=True)

    if not size_9x16 and not size_4x5:
        st.warning("少なくとも1つのサイズを選択してください")
        return

    # Calculate count
    size_count = sum([size_9x16, size_4x5])
    total_count = len(st.session_state.selected_banners) * size_count

    st.info(f"生成枚数: {total_count}枚")

    # Generate button
    if st.button("縦長バナーを生成", type="primary", use_container_width=True):
        size_keys = []
        if size_9x16:
            size_keys.append("9x16")
        if size_4x5:
            size_keys.append("4x5")

        with st.spinner(f"{total_count}枚の縦長バナーを生成中..."):
            try:
                success = generate_vertical_workflow(
                    st.session_state.selected_banners,
                    size_keys
                )

                if success:
                    st.success(f"✅ {total_count}枚の縦長バナーを生成しました！")
                    st.rerun()
                else:
                    st.error("縦長バナー生成に失敗しました")

            except Exception as e:
                st.error(f"エラーが発生しました: {str(e)}")
                logger.error(f"Vertical generation error: {traceback.format_exc()}")

    # Display vertical banners
    if st.session_state.vertical_banners:
        st.header("生成された縦長バナー")

        # Group by size
        by_size = {}
        for spec in st.session_state.vertical_banners:
            size_key = f"{spec.width}x{spec.height}"
            if size_key not in by_size:
                by_size[size_key] = []
            by_size[size_key].append(spec)

        for size_key, specs in by_size.items():
            st.subheader(size_key)

            cols_per_row = 3
            for i in range(0, len(specs), cols_per_row):
                cols = st.columns(cols_per_row)

                for j, col in enumerate(cols):
                    if i + j < len(specs):
                        spec = specs[i + j]

                        with col:
                            if spec.output_path and Path(spec.output_path).exists():
                                st.image(spec.output_path, use_container_width=True)
                                st.caption(f"C{spec.concept_id:02d}_{spec.template_id}")
                            else:
                                st.error("画像が見つかりません")


def generate_banners_workflow(
    lp_url: str,
    operator: str,
    case_name: Optional[str],
    num_candidates: int,
    num_final: int
) -> bool:
    """
    Complete workflow to generate 20 banners

    Returns:
        True if successful
    """
    try:
        # Initialize
        run_id = generate_run_id()
        st.session_state.run_id = run_id

        run_metadata = RunMetadata.create(run_id, operator, lp_url, case_name)

        progress_bar = st.progress(0)
        status_text = st.empty()

        # Step 1: Scrape LP
        status_text.text("LP情報を取得中...")
        progress_bar.progress(10)

        lp_data = scrape_lp(lp_url, run_id)
        st.session_state.lp_data = lp_data

        # Step 2: Generate concepts
        status_text.text("コンセプトを生成中...")
        progress_bar.progress(20)

        text_ai = TextAI()
        concepts = text_ai.generate_concepts(lp_data, num_candidates, num_final)
        st.session_state.concepts = concepts

        # Step 3: Generate banner specs
        status_text.text("バナー仕様を生成中...")
        progress_bar.progress(30)

        specs = generate_banner_specs(run_id, concepts)

        # TEMPORARY: Limit to 1 banner for testing (remove this later)
        specs = specs[:1]
        logger.info(f"TESTING MODE: Limited to {len(specs)} banner(s)")

        # Step 4: Generate complete banners (reference-based approach)
        status_text.text(f"完成バナーを生成中（{len(specs)}枚）...")
        progress_bar.progress(40)

        image_client = ImageClient()

        # Get brand colors from vision analysis (shared across all banners)
        brand_colors = lp_data.brand_colors if hasattr(lp_data, 'brand_colors') else []

        for i, spec in enumerate(specs):
            status_text.text(f"バナーを生成中 {i+1}/{len(specs)}... (2段階生成: 分析→生成)")
            progress_bar.progress(40 + int((i / len(specs)) * 45))

            # Select multiple reference images for better quality
            try:
                reference_paths = select_reference_images(count=3, aspect_ratio="1:1")
                logger.info(f"Using {len(reference_paths)} references for 2-stage generation")
            except FileNotFoundError as e:
                logger.warning(f"No reference images found: {e}, using fallback")
                reference_paths = []

            # Build product context from LP analysis for visual element generation
            product_context = {
                "industry": lp_data.industry or "",
                "lp_summary": lp_data.lp_summary or "",
                "target_persona": lp_data.target_persona or "",
                "competitive_advantage": lp_data.competitive_advantage or "",
                "design_style": lp_data.design_style or ""
            }

            # Generate complete banner using multiple references (2-stage approach)
            if reference_paths:
                banner_path = image_client.generate_banner_from_references(
                    reference_image_paths=reference_paths,
                    headline=spec.headline,
                    subcopy=spec.subcopy,
                    cta=spec.cta,
                    brand_colors=brand_colors,
                    aspect_ratio="1:1",
                    product_context=product_context
                )
            else:
                # Fallback to integrated generation without reference
                logger.warning("Reference paths not available, falling back to integrated generation")
                design_hint = spec.bg_prompt.split(". high quality")[0] if ". high quality" in spec.bg_prompt else spec.bg_prompt
                design_hint = design_hint.split(". IMPORTANT:")[0] if ". IMPORTANT:" in design_hint else design_hint

                banner_path = image_client.generate_banner(
                    headline=spec.headline,
                    subcopy=spec.subcopy,
                    cta=spec.cta,
                    design_hint=design_hint,
                    aspect_ratio="1:1"
                )

            # Copy banner to output directory
            run_dir = get_run_dir(spec.run_id)
            out_dir = ensure_dir(run_dir / "out")
            filename = get_banner_filename(
                spec.concept_id,
                spec.template_id,
                spec.width,
                spec.height
            )
            output_path = out_dir / filename

            # Copy generated banner to output directory
            shutil.copy(banner_path, output_path)

            # Set paths in spec
            spec.bg_image_url = banner_path
            spec.output_path = str(output_path)

        # Step 5: (Rendering step removed - banners already complete)
        progress_bar.progress(85)

        # Step 6: Evaluate banners (optional)
        if st.session_state.get('enable_evaluation', True):
            status_text.text("バナーを評価中...")
            progress_bar.progress(90)

            evaluator = BannerEvaluator()

            for i, spec in enumerate(specs):
                status_text.text(f"評価中 {i+1}/{len(specs)}...")
                progress_bar.progress(90 + int((i / len(specs)) * 5))

                if spec.output_path:
                    scores = evaluator.evaluate(spec, Path(spec.output_path))
                    spec.scores = scores
        else:
            status_text.text("評価をスキップ...")
            progress_bar.progress(95)

        # Step 7: Save specs
        status_text.text("仕様を保存中...")
        progress_bar.progress(95)

        for spec in specs:
            save_banner_spec(spec)

        # Complete
        progress_bar.progress(100)
        status_text.text("完了！")

        st.session_state.banners = specs
        run_metadata.status = "completed"

        return True

    except Exception as e:
        logger.error(f"Workflow error: {traceback.format_exc()}")
        run_metadata.status = "failed"
        run_metadata.error_message = str(e)
        raise


def generate_vertical_workflow(
    selected_specs: List[BannerSpec],
    size_keys: List[str]
) -> bool:
    """
    Generate vertical banners from selected specs

    Returns:
        True if successful
    """
    try:
        run_metadata = RunMetadata(
            run_id=st.session_state.run_id,
            timestamp="",
            operator=st.session_state.operator,
            lp_url=st.session_state.lp_url,
            status="processing"
        )

        progress_bar = st.progress(0)
        status_text = st.empty()

        image_client = ImageClient()
        vertical_specs = []

        total_count = len(selected_specs) * len(size_keys)
        current = 0

        for spec in selected_specs:
            # Generate vertical specs
            v_specs = generate_vertical_specs(spec, size_keys)

            for v_spec in v_specs:
                current += 1
                status_text.text(f"生成中 {current}/{total_count}...")
                progress_bar.progress(int((current / total_count) * 90))

                # Expand background to vertical
                expansion_prompt = create_vertical_expansion_prompt(
                    v_spec.bg_prompt,
                    v_spec.size_key
                )

                bg_path = image_client.edit_background_vertical(
                    spec.bg_image_url,
                    expansion_prompt,
                    v_spec.size_key
                )

                v_spec.bg_image_url = bg_path

                # Render
                render_banner(v_spec)

                # Save spec
                save_banner_spec(v_spec)

                vertical_specs.append(v_spec)

        status_text.text("完了！")
        progress_bar.progress(100)

        st.session_state.vertical_banners.extend(vertical_specs)

        return True

    except Exception as e:
        logger.error(f"Vertical workflow error: {traceback.format_exc()}")
        raise


if __name__ == "__main__":
    main()
