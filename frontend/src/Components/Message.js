function Message({ text }) {
  return (
    <div style={styles.msg}>
      {text}
    </div>
  );
}

const styles = {
  msg: {
    background: "#f1f1f1",
    padding: "10px",
    borderRadius: "10px",
    marginTop: "10px",
    maxWidth: "60%",
  },
};

export default Message;